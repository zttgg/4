/**
 * routes/ai.js —— AI 能力接口：多轮对话（含流式）与评论结构化分析
 * 所有接口统一返回 { code, msg, data }，code === 0 表示成功
 * 作者：24001011029 赵雨欣
 */
const express = require('express');
const db = require('../db');
const llm = require('../llm');
const { analyzeComment } = require('../harness');
const { ASSISTANT_SYSTEM, SUMMARY_SYSTEM, SERVICE_SYSTEM } = require('../prompts');

const router = express.Router();
const MAX_INPUT = 4000;

const ok = (data, msg = 'ok') => ({ code: 0, msg, data });
const fail = (code, msg) => ({ code, msg, data: null });
const estimateTokens = (text) => Math.ceil(String(text || '').length / 1.6);

/** 把更早的对话压缩成摘要，写入 sessions.summary */
async function summarizeOld(session, dropped) {
  const plain = dropped
    .map((m) => `${m.role === 'user' ? '用户' : '助手'}：${m.content.slice(0, 120)}`)
    .join('\n');
  const prefix = session.summary ? `已有摘要：${session.summary}\n\n` : '';
  try {
    if (llm.isMock()) {
      return `（模拟摘要）早前 ${dropped.length} 条对话：${plain.replace(/\n/g, ' ').slice(0, 100)}`;
    }
    const res = await llm.chat(
      [
        { role: 'system', content: SUMMARY_SYSTEM },
        { role: 'user', content: prefix + plain }
      ],
      { temperature: 0.3 }
    );
    return res.content.trim().slice(0, 300);
  } catch (e) {
    console.warn('[context] 摘要生成失败，使用截断兜底：', e.message);
    return `${prefix}${plain}`.slice(0, 300);
  }
}

/**
 * 构建请求上下文：system + 历史摘要 + 最近若干条消息（受字符预算约束）
 */
async function buildContext(sessionId) {
  const session = await db.getSession(sessionId);
  const rows = await db.getMessages(sessionId);
  const budget = Number(process.env.MAX_CONTEXT_CHARS || 3000);

  let used = 0;
  const kept = [];
  for (let i = rows.length - 1; i >= 0; i--) {
    const len = String(rows[i].content || '').length;
    if (used + len > budget && kept.length >= 2) break;
    used += len;
    kept.unshift({ role: rows[i].role, content: rows[i].content });
  }

  const dropped = rows.slice(0, rows.length - kept.length);
  if (dropped.length >= 4) {
    const summary = await summarizeOld(session, dropped);
    await db.saveSummary(sessionId, summary);
    session.summary = summary;
  }

  const messages = [{ role: 'system', content: ASSISTANT_SYSTEM }];
  if (session.summary) {
    messages.push({ role: 'system', content: `【早前对话摘要】${session.summary}` });
  }
  return { messages: messages.concat(kept), session };
}

function validateContent(content) {
  if (typeof content !== 'string' || !content.trim()) return 'content 不能为空';
  if (content.length > MAX_INPUT) return `content 超长（上限 ${MAX_INPUT} 字）`;
  return null;
}

/** 非流式对话：POST /api/ai/chat  { sessionId?, content, platform? } */
router.post('/chat', async (req, res) => {
  const { sessionId, content, platform } = req.body || {};
  const err = validateContent(content);
  if (err) return res.json(fail(4001, err));

  try {
    let sid = Number(sessionId) || 0;
    if (sid) {
      const exists = await db.getSession(sid);
      if (!exists) return res.json(fail(4004, '会话不存在'));
    } else {
      const session = await db.createSession(content.trim().slice(0, 16));
      sid = session.id;
    }

    await db.addMessage(sid, 'user', content.trim(), estimateTokens(content));
    const { messages } = await buildContext(sid);

    const result = await llm.chat(messages, {
      temperature: Number(process.env.LLM_TEMPERATURE || 0.7),
      platform: platform || 'ark'
    });
    const reply = result.content;
    await db.addMessage(sid, 'assistant', reply, estimateTokens(reply));

    res.json(ok({ sessionId: sid, reply, mock: llm.isMock(), model: llm.getModel(platform || 'ark') }));
  } catch (e) {
    console.error('[api/ai/chat] 失败：', e.message);
    res.json(fail(e.code || 5001, '大模型调用失败：' + e.message));
  }
});

/** 流式对话：POST /api/ai/chat/stream  { sessionId?, content, platform? } */
router.post('/chat/stream', async (req, res) => {
  const { sessionId, content, platform } = req.body || {};
  const err = validateContent(content);
  if (err) return res.status(200).json(fail(4001, err));

  res.setHeader('Content-Type', 'text/event-stream; charset=utf-8');
  res.setHeader('Cache-Control', 'no-cache, no-transform');
  res.setHeader('Connection', 'keep-alive');
  res.setHeader('X-Accel-Buffering', 'no');
  res.flushHeaders();

  const send = (event, data) => res.write(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`);
  const ctrl = new AbortController();
  let closed = false;
  // 监听响应流关闭：只有客户端提前断开（writableEnded 为 false）才中断模型调用
  res.on('close', () => {
    if (!res.writableEnded) {
      closed = true;
      ctrl.abort();
    }
  });

  let sid = Number(sessionId) || 0;
  let full = '';
  try {
    if (sid) {
      const exists = await db.getSession(sid);
      if (!exists) {
        send('error', { code: 4004, msg: '会话不存在' });
        return res.end();
      }
    } else {
      const session = await db.createSession(content.trim().slice(0, 16));
      sid = session.id;
    }

    await db.addMessage(sid, 'user', content.trim(), estimateTokens(content));
    const { messages } = await buildContext(sid);
    console.log('[api/ai/chat/stream] 发送给模型的 messages：', JSON.stringify(messages).slice(0, 1200));
    send('meta', { sessionId: sid, mock: llm.isMock(), model: llm.getModel(platform || 'ark') });

    await llm.chatStream(
      messages,
      (delta) => {
        full += delta;
        if (!closed) send('delta', { text: delta });
      },
      {
        signal: ctrl.signal,
        temperature: Number(process.env.LLM_TEMPERATURE || 0.7),
        platform: platform || 'ark'
      }
    );

    if (full.trim()) await db.addMessage(sid, 'assistant', full, estimateTokens(full));
    if (!closed) send('done', { sessionId: sid, reply: full, mock: llm.isMock() });
  } catch (e) {
    // 用户中断时保留已生成的部分内容，避免历史记录断层
    if (full.trim()) {
      await db
        .addMessage(sid, 'assistant', full, estimateTokens(full))
        .catch(() => {});
    }
    if (!closed) {
      console.error('[api/ai/chat/stream] 失败：', e.message);
      send('error', { code: e.code || 5001, msg: '大模型调用失败：' + e.message });
    }
  } finally {
    if (!res.writableEnded) res.end();
  }
});

/** 评论情感分析（Harness Engineering）：POST /api/ai/analyze  { text, platform? } */
router.post('/analyze', async (req, res) => {
  const { text, platform } = req.body || {};
  if (typeof text !== 'string' || !text.trim()) {
    return res.json(fail(4001, 'text 不能为空'));
  }
  if (text.length > 1000) return res.json(fail(4001, 'text 超长（上限 1000 字）'));

  try {
    const out = await analyzeComment(text.trim(), { platform: platform || 'ark' });
    const saved = await db.addAnalysis({
      raw_text: text.trim(),
      sentiment: out.result.sentiment,
      confidence: out.result.confidence,
      aspects: out.result.aspects,
      entities: out.result.entities,
      summary: out.result.summary,
      need_review: out.result.need_review,
      model: llm.getModel(platform || 'ark'),
      latency_ms: out.latency
    });
    res.json(
      ok({
        id: saved.id,
        raw_text: text.trim(),
        analysis: out.result,
        attempts: out.attempts,
        latency_ms: out.latency,
        source: out.source,
        mock: out.mock,
        model: llm.getModel(platform || 'ark'),
        raw_output: out.raw
      })
    );
  } catch (e) {
    console.error('[api/ai/analyze] 失败：', e.message);
    res.json(fail(e.code || 5001, '评论分析失败：' + e.message));
  }
});

/** 历史分析记录：GET /api/ai/analyses?limit=10 */
router.get('/analyses', async (req, res) => {
  try {
    const limit = Math.min(Number(req.query.limit) || 10, 50);
    res.json(ok(await db.listAnalyses(limit)));
  } catch (e) {
    res.json(fail(5000, '读取分析记录失败：' + e.message));
  }
});

/** 可用平台列表：GET /api/ai/platforms */
router.get('/platforms', (req, res) => {
  res.json(ok(llm.getAvailablePlatforms()));
});

/** 中华美食街在线客服：POST /api/ai/service  { sessionId?, content, platform? } */
router.post('/service', async (req, res) => {
  const { sessionId, content, platform } = req.body || {};
  const err = validateContent(content);
  if (err) return res.json(fail(4001, err));

  try {
    let sid = Number(sessionId) || 0;
    if (sid) {
      const exists = await db.getSession(sid);
      if (!exists) return res.json(fail(4004, '会话不存在'));
    } else {
      const session = await db.createSession(content.trim().slice(0, 16));
      sid = session.id;
    }

    await db.addMessage(sid, 'user', content.trim(), estimateTokens(content));

    // 客服人设：覆盖默认 system prompt
    const session = await db.getSession(sid);
    const rows = await db.getMessages(sid);
    const messages = [{ role: 'system', content: SERVICE_SYSTEM }];
    rows.forEach((m) => messages.push({ role: m.role, content: m.content }));

    const result = await llm.chat(messages, {
      temperature: 0.7,
      platform: platform || 'ark'
    });
    const reply = result.content;
    await db.addMessage(sid, 'assistant', reply, estimateTokens(reply));

    res.json(ok({ sessionId: sid, reply, mock: llm.isMock(), model: llm.getModel(platform || 'ark') }));
  } catch (e) {
    console.error('[api/ai/service] 失败：', e.message);
    res.json(fail(e.code || 5001, '客服服务调用失败：' + e.message));
  }
});

module.exports = router;
