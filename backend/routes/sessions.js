/**
 * routes/sessions.js —— 会话管理：列表 / 新建 / 重命名 / 删除 / 历史消息
 * 作者：24001011029 赵雨欣
 */
const express = require('express');
const db = require('../db');

const router = express.Router();
const ok = (data) => ({ code: 0, msg: 'ok', data });
const fail = (code, msg) => ({ code, msg, data: null });

/** GET /api/sessions */
router.get('/', async (req, res) => {
  try {
    res.json(ok(await db.listSessions()));
  } catch (e) {
    res.json(fail(5000, '读取会话列表失败：' + e.message));
  }
});

/** POST /api/sessions { title } */
router.post('/', async (req, res) => {
  try {
    const title = String((req.body || {}).title || '新的对话').trim().slice(0, 30);
    res.json(ok(await db.createSession(title)));
  } catch (e) {
    res.json(fail(5000, '创建会话失败：' + e.message));
  }
});

/** PATCH /api/sessions/:id { title } */
router.patch('/:id', async (req, res) => {
  const id = Number(req.params.id);
  const title = String((req.body || {}).title || '').trim();
  if (!title) return res.json(fail(4001, 'title 不能为空'));
  try {
    const session = await db.getSession(id);
    if (!session) return res.json(fail(4004, '会话不存在'));
    res.json(ok(await db.renameSession(id, title)));
  } catch (e) {
    res.json(fail(5000, '重命名失败：' + e.message));
  }
});

/** DELETE /api/sessions/:id */
router.delete('/:id', async (req, res) => {
  const id = Number(req.params.id);
  try {
    const session = await db.getSession(id);
    if (!session) return res.json(fail(4004, '会话不存在'));
    await db.deleteSession(id);
    res.json(ok({ id }));
  } catch (e) {
    res.json(fail(5000, '删除会话失败：' + e.message));
  }
});

/** GET /api/sessions/:id/messages */
router.get('/:id/messages', async (req, res) => {
  const id = Number(req.params.id);
  try {
    const session = await db.getSession(id);
    if (!session) return res.json(fail(4004, '会话不存在'));
    const rows = await db.getMessages(id);
    res.json(
      ok({
        session,
        messages: rows.map((m) => ({
          id: m.id,
          role: m.role,
          content: m.content,
          created_at: m.created_at
        }))
      })
    );
  } catch (e) {
    res.json(fail(5000, '读取历史消息失败：' + e.message));
  }
});

module.exports = router;
