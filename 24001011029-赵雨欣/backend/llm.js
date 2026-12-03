/**
 * llm.js —— 大模型调用封装（OpenAI 兼容的 chat/completions 协议）
 * API Key 只在服务端读取，任何返回给前端的数据都不包含密钥。
 * 作者：24001011029 赵雨欣
 */

const BASE_URL = (process.env.LLM_BASE_URL || 'https://api.siliconflow.cn/v1').replace(/\/+$/, '');
const MODEL = process.env.LLM_MODEL || 'deepseek-ai/DeepSeek-V4-Flash';
const TIMEOUT = Number(process.env.LLM_TIMEOUT_MS || 60000);

function isMock() {
  return process.env.LLM_MOCK === '1';
}

function assertConfig() {
  if (!isMock() && !process.env.LLM_API_KEY) {
    const err = new Error('未配置 LLM_API_KEY，请在 backend/.env 中填写密钥（或设置 LLM_MOCK=1 联调）');
    err.code = 5002;
    throw err;
  }
}

/* ---------------- 本地模拟：仅用于没有 Key 时联调页面 ---------------- */
function mockReply(userText) {
  const topic = (userText || '这条视频').replace(/\s+/g, ' ').slice(0, 24);
  return `> 本地模拟回复（未调用真实模型）。在 backend/.env 填入 LLM_API_KEY 并把 LLM_MOCK 改为 0 即可切换为真实模型。

## 3 条备选标题
1. ${topic}，我赌你没见过这个角度（推荐：制造悬念，适合前 3 秒钩子）
2. 拍 ${topic} 的三个土办法，第 2 个最出片（推荐：数字结构 + 干货预期）
3. 别急着划走，${topic} 的细节全在这（推荐：强留人，适合完播率）

## 短视频脚本
【钩子】0-3 秒：先放最反常识的一帧画面，配一句「先别划走，这个细节 90% 的人没注意」。
【正文】4-20 秒：按「环境交代 → 关键动作特写 → 结果呈现」三镜推进，每镜不超过 5 秒。
【结尾】21-30 秒：口播「同款机位我放在评论区了，拍完记得回来交作业」，引导评论互动。

## 优化建议
- 封面主标题控制在 12 字内，用高对比字体。
- 结尾留一个具体问题，比「求点赞」的互动率高。`;
}

const MOCK_NEG = ['慢', '差', '烂', '退货', '垃圾', '失望', '贵', '骗', '吐槽', '已读不回', '压烂'];
const MOCK_POS = ['好', '喜欢', '满意', '推荐', '好吃', '出片', '划算', '赞', '回购', '快'];

function mockAnalysis(text) {
  const t = String(text || '');
  const neg = MOCK_NEG.filter((w) => t.includes(w)).length;
  const pos = MOCK_POS.filter((w) => t.includes(w)).length;
  let sentiment = 'neutral';
  let confidence = 0.62;
  if (neg > pos) {
    sentiment = 'negative';
    confidence = Math.min(0.95, 0.68 + neg * 0.08);
  } else if (pos > neg) {
    sentiment = 'positive';
    confidence = Math.min(0.95, 0.68 + pos * 0.08);
  }
  const aspects = [];
  const dict = {
    物流: ['物流', '快递', '发货', '到货', '配送'],
    包装: ['包装', '盒子', '压烂', '破损'],
    口味: ['好吃', '难吃', '口味', '味道'],
    价格: ['贵', '便宜', '性价比', '划算'],
    服务: ['客服', '服务', '态度', '售后'],
    质量: ['质量', '做工', '版型', '材质']
  };
  Object.keys(dict).forEach((k) => {
    if (dict[k].some((w) => t.includes(w))) aspects.push(k);
  });
  return {
    sentiment,
    confidence: Number(confidence.toFixed(2)),
    aspects: aspects.slice(0, 4),
    entities: [],
    summary: t.slice(0, 28),
    need_review: confidence < 0.6
  };
}

/* ---------------- 真实请求 ---------------- */
async function requestStream(messages, onDelta, signal, temperature) {
  assertConfig();

  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), TIMEOUT);
  const onAbort = () => ctrl.abort();
  if (signal) signal.addEventListener('abort', onAbort);

  try {
    const resp = await fetch(`${BASE_URL}/chat/completions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${process.env.LLM_API_KEY}`
      },
      body: JSON.stringify({
        model: MODEL,
        messages,
        stream: true,
        temperature: temperature == null ? Number(process.env.LLM_TEMPERATURE || 0.7) : temperature
      }),
      signal: ctrl.signal
    });

    if (!resp.ok) {
      const text = await resp.text();
      throw new Error(`模型服务返回 ${resp.status}：${text.slice(0, 200)}`);
    }

    const reader = resp.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';
    let full = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split('\n\n');
      buffer = parts.pop() || '';
      for (const part of parts) {
        const line = part.split('\n').find((l) => l.startsWith('data:'));
        if (!line) continue;
        const payload = line.replace(/^data:\s*/, '').trim();
        if (!payload || payload === '[DONE]') continue;
        try {
          const json = JSON.parse(payload);
          const delta = json.choices?.[0]?.delta?.content || '';
          if (delta) {
            full += delta;
            onDelta(delta);
          }
        } catch (e) {
          /* 单块解析失败不影响整体流 */
        }
      }
    }
    return full;
  } finally {
    clearTimeout(timer);
    if (signal) signal.removeEventListener('abort', onAbort);
  }
}

async function requestJSON(messages, temperature, jsonMode) {
  assertConfig();
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), TIMEOUT);
  try {
    const body = {
      model: MODEL,
      messages,
      stream: false,
      temperature: temperature == null ? Number(process.env.LLM_TEMPERATURE || 0.7) : temperature
    };
    if (jsonMode) body.response_format = { type: 'json_object' };

    const resp = await fetch(`${BASE_URL}/chat/completions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${process.env.LLM_API_KEY}`
      },
      body: JSON.stringify(body),
      signal: ctrl.signal
    });
    if (!resp.ok) {
      const text = await resp.text();
      throw new Error(`模型服务返回 ${resp.status}：${text.slice(0, 200)}`);
    }
    const data = await resp.json();
    return {
      content: data.choices?.[0]?.message?.content || '',
      usage: data.usage || null
    };
  } finally {
    clearTimeout(timer);
  }
}

/** 非流式对话（结构化输出 / 摘要复用） */
async function chat(messages, options = {}) {
  if (isMock()) {
    await new Promise((r) => setTimeout(r, 300));
    return { content: mockReply(messages[messages.length - 1]?.content), usage: null, mock: true };
  }
  return requestJSON(messages, options.temperature, options.json);
}

/** 流式对话：逐块回调增量文本 */
async function chatStream(messages, onDelta, options = {}) {
  if (isMock()) {
    const text = mockReply(messages[messages.length - 1]?.content);
    for (let i = 0; i < text.length; i += 6) {
      if (options.signal?.aborted) break;
      onDelta(text.slice(i, i + 6));
      await new Promise((r) => setTimeout(r, 18));
    }
    return { content: text, mock: true };
  }
  const content = await requestStream(messages, onDelta, options.signal, options.temperature);
  return { content, mock: false };
}

module.exports = {
  isMock,
  chat,
  chatStream,
  mockAnalysis,
  model: MODEL
};
