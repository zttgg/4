/**
 * harness.js —— Harness Engineering：把自然语言评论变成可信的结构化 JSON
 * 流程：定义结构 → 少样本提示 → 模型输出 → 解析 → 字段/类型校验 → 失败重试 → 兜底
 * 作者：24001011029 赵雨欣
 */
const llm = require('./llm');
const { ANALYZE_SYSTEM, buildRepairPrompt } = require('./prompts');

const SENTIMENTS = ['positive', 'neutral', 'negative'];
const ENTITY_TYPES = ['brand', 'product', 'person', 'place', 'other'];
const MAX_ATTEMPTS = 3;

/** 从模型输出中提取 JSON（兼容 ```json 围栏与前后废话） */
function extractJSON(raw) {
  let s = String(raw == null ? '' : raw).trim();
  const fence = s.match(/```(?:json)?\s*([\s\S]*?)```/i);
  if (fence) s = fence[1].trim();
  const start = s.indexOf('{');
  const end = s.lastIndexOf('}');
  if (start === -1 || end === -1 || end <= start) {
    throw new Error('输出中没有找到 JSON 对象');
  }
  try {
    return JSON.parse(s.slice(start, end + 1));
  } catch (e) {
    throw new Error(`JSON 解析失败：${e.message}`);
  }
}

/** 字段与类型校验，返回归一化后的对象；不合法则抛出带原因的错误 */
function validate(obj) {
  if (!obj || typeof obj !== 'object' || Array.isArray(obj)) {
    throw new Error('顶层必须是 JSON 对象');
  }
  const errors = [];

  if (!SENTIMENTS.includes(obj.sentiment)) {
    errors.push('sentiment 必须是 positive/neutral/negative 之一');
  }

  const confidence = Number(obj.confidence);
  if (!Number.isFinite(confidence) || confidence < 0 || confidence > 1) {
    errors.push('confidence 必须是 0~1 之间的数字');
  }

  if (!Array.isArray(obj.aspects) || !obj.aspects.every((a) => typeof a === 'string')) {
    errors.push('aspects 必须是字符串数组');
  }

  let entities = [];
  if (!Array.isArray(obj.entities)) {
    errors.push('entities 必须是数组');
  } else {
    entities = obj.entities
      .filter((e) => e && typeof e === 'object')
      .map((e) => ({
        name: String(e.name || '').trim(),
        type: ENTITY_TYPES.includes(e.type) ? e.type : 'other'
      }))
      .filter((e) => e.name)
      .slice(0, 3);
  }

  if (typeof obj.summary !== 'string' || !obj.summary.trim()) {
    errors.push('summary 必须是非空字符串');
  }

  if (typeof obj.need_review !== 'boolean') {
    errors.push('need_review 必须是布尔值');
  }

  if (errors.length) throw new Error(errors.join('；'));

  const conf = Number(confidence.toFixed(2));
  return {
    sentiment: obj.sentiment,
    confidence: conf,
    aspects: obj.aspects.slice(0, 4).map((a) => a.trim()).filter(Boolean),
    entities,
    summary: obj.summary.trim().slice(0, 30),
    // 低置信度强制标记人工复核，避免模型自评过于乐观
    need_review: obj.need_review === true || conf < 0.6
  };
}

/**
 * 分析一条评论
 * @param {string} text 原始评论
 * @param {object} options { platform }
 * @returns {Promise<{result:object, attempts:number, raw:string, latency:number, mock:boolean, source:string}>}
 */
async function analyzeComment(text, options = {}) {
  const started = Date.now();
  const messages = [
    { role: 'system', content: ANALYZE_SYSTEM },
    { role: 'user', content: String(text).slice(0, 1000) }
  ];
  let lastError = null;
  let lastRaw = '';

  for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
    try {
      let raw;
      if (llm.isMock()) {
        await new Promise((r) => setTimeout(r, 260));
        raw = JSON.stringify(llm.mockAnalysis(text));
      } else {
        const res = await llm.chat(messages, {
          temperature: 0.2,
          json: true,
          platform: options.platform
        });
        raw = res.content;
      }
      lastRaw = raw;
      const parsed = extractJSON(raw);
      const result = validate(parsed);
      return {
        result,
        attempts: attempt,
        raw,
        latency: Date.now() - started,
        mock: llm.isMock(),
        source: 'llm'
      };
    } catch (e) {
      lastError = e;
      console.warn(`[harness] 第 ${attempt} 次输出未通过校验：${e.message}`);
      messages.push({ role: 'assistant', content: lastRaw || '(空)' });
      messages.push({ role: 'user', content: buildRepairPrompt(lastRaw, e.message) });
    }
  }

  // 兜底：宁可标记人工复核，也不把未校验的数据写库
  return {
    result: {
      sentiment: 'neutral',
      confidence: 0.3,
      aspects: [],
      entities: [],
      summary: String(text).slice(0, 30),
      need_review: true
    },
    attempts: MAX_ATTEMPTS,
    raw: lastRaw,
    latency: Date.now() - started,
    mock: llm.isMock(),
    source: 'fallback',
    error: lastError ? lastError.message : '未知错误'
  };
}

module.exports = { analyzeComment, extractJSON, validate };
