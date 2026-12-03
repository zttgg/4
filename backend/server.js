/**
 * server.js —— Express 中间层入口
 * 职责：托管前端页面、处理跨域、统一响应格式、转发大模型请求、记录请求日志
 * 说明：API Key 只在服务端 .env 中读取，前端永远拿不到密钥
 * 作者：24001011029 赵雨欣
 */
const path = require('path');
require('dotenv').config({ path: path.join(__dirname, '.env') });

const express = require('express');
const cors = require('cors');
const db = require('./db');
const llm = require('./llm');
const aiRoutes = require('./routes/ai');
const sessionRoutes = require('./routes/sessions');

const app = express();
const PORT = Number(process.env.PORT || 8325);
const ROOT = path.resolve(__dirname, '..'); // 前端页面所在目录（静态托管根）

app.disable('x-powered-by');
app.use(cors({ origin: '*' }));
app.use(express.json({ limit: '1mb' }));

/* 请求日志：方法、路径、状态码、耗时 */
app.use((req, res, next) => {
  const started = Date.now();
  res.on('finish', () => {
    console.log(
      `[${new Date().toLocaleTimeString('zh-CN', { hour12: false })}] ${req.method} ${req.originalUrl} -> ${res.statusCode} (${Date.now() - started}ms)`
    );
  });
  next();
});

/* 后端源码、依赖与 .env 不对外暴露 */
app.use(['/backend', '/node_modules', '/.git'], (req, res) => {
  res.status(404).json({ code: 4040, msg: 'Not Found', data: null });
});

/* 前端静态资源：页面、CSS、JS、图片 */
app.use(
  express.static(ROOT, {
    extensions: ['html'],
    dotfiles: 'ignore',
    index: 'index.html'
  })
);

/* 健康检查：前端据此判断是否处于本地模拟模式 */
app.get('/api/health', (req, res) => {
  res.json({
    code: 0,
    msg: 'ok',
    data: {
      service: 'douyin-llm-backend',
      mode: db.mode,
      mock: llm.isMock(),
      model: llm.model,
      time: new Date().toISOString()
    }
  });
});

app.use('/api/ai', aiRoutes);
app.use('/api/sessions', sessionRoutes);

/* 未匹配的接口统一返回 JSON，避免前端拿到 HTML */
app.use('/api', (req, res) => {
  res.status(404).json({ code: 4040, msg: '接口不存在', data: null });
});

/* 错误兜底：JSON 解析失败、请求体过大等 */
app.use((err, req, res, next) => {
  console.error('[server] 未捕获错误：', err.message);
  res.status(err.status || 500).json({
    code: err.status === 400 ? 4001 : 5000,
    msg: err.message || '服务器内部错误',
    data: null
  });
});

(async () => {
  await db.init();
  app.listen(PORT, () => {
    console.log('──────────────────────────────────────────────');
    console.log(`  抖音 LLM 应用已启动：http://localhost:${PORT}/ai-chat.html`);
    console.log(`  数据存储：${db.mode === 'mysql' ? 'MySQL' : '内存（降级）'}`);
    console.log(`  模型服务：${llm.model}${llm.isMock() ? '（本地模拟模式）' : ''}`);
    console.log('──────────────────────────────────────────────');
  });
})();
