/**
 * db.js —— MySQL 8.0 持久化层
 * 正常情况使用 MySQL 连接池；数据库不可用时降级到内存存储，仅用于本地联调。
 * 作者：24001011029 赵雨欣
 */
const mysql = require('mysql2/promise');

const cfg = {
  host: process.env.DB_HOST || '127.0.0.1',
  port: Number(process.env.DB_PORT || 3306),
  user: process.env.DB_USER || 'root',
  password: process.env.DB_PASSWORD || '',
  database: process.env.DB_NAME || 'douyin_llm'
};

let pool = null;
let mode = 'mysql';

/* ---------------- 内存降级存储（只在 MySQL 不可用时启用） ---------------- */
const memory = {
  sessions: [],
  messages: [],
  analyses: [],
  seq: { session: 0, message: 0, analysis: 0 }
};

function memoryApi() {
  const now = () =>
    new Date().toISOString().slice(0, 19).replace('T', ' ');
  return {
    createSession(title = '新的对话') {
      const row = {
        id: ++memory.seq.session,
        title,
        summary: null,
        created_at: now(),
        updated_at: now()
      };
      memory.sessions.unshift(row);
      return row;
    },
    listSessions() {
      return memory.sessions.map((s) =>
        Object.assign({}, s, {
          message_count: memory.messages.filter((m) => m.session_id === s.id)
            .length
        })
      );
    },
    getSession(id) {
      return memory.sessions.find((s) => s.id === Number(id)) || null;
    },
    renameSession(id, title) {
      const s = this.getSession(id);
      if (s) {
        s.title = title;
        s.updated_at = now();
      }
      return s;
    },
    deleteSession(id) {
      memory.sessions = memory.sessions.filter((s) => s.id !== Number(id));
      memory.messages = memory.messages.filter(
        (m) => m.session_id !== Number(id)
      );
    },
    getMessages(sessionId) {
      return memory.messages.filter(
        (m) => m.session_id === Number(sessionId)
      );
    },
    addMessage(sessionId, role, content, tokens = 0) {
      const row = {
        id: ++memory.seq.message,
        session_id: Number(sessionId),
        role,
        content,
        tokens,
        created_at: now()
      };
      memory.messages.push(row);
      const s = this.getSession(sessionId);
      if (s) s.updated_at = now();
      return row;
    },
    saveSummary(sessionId, summary) {
      const s = this.getSession(sessionId);
      if (s) s.summary = summary;
    },
    addAnalysis(a) {
      const row = Object.assign({ id: ++memory.seq.analysis, created_at: now() }, a);
      memory.analyses.unshift(row);
      return row;
    },
    listAnalyses(limit = 10) {
      return memory.analyses.slice(0, limit);
    }
  };
}

const mem = memoryApi();

/* ---------------- 初始化 ---------------- */
async function init() {
  try {
    const base = {
      host: cfg.host,
      port: cfg.port,
      user: cfg.user,
      password: cfg.password,
      charset: 'utf8mb4'
    };
    // 先连一次服务，确保库存在
    const root = await mysql.createConnection(base);
    await root.query(
      `CREATE DATABASE IF NOT EXISTS \`${cfg.database}\` DEFAULT CHARACTER SET utf8mb4`
    );
    await root.end();

    pool = mysql.createPool(
      Object.assign({}, base, {
        database: cfg.database,
        waitForConnections: true,
        connectionLimit: 10,
        timezone: '+08:00'
      })
    );

    await pool.query(`CREATE TABLE IF NOT EXISTS sessions (
      id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
      title VARCHAR(100) NOT NULL DEFAULT '新的对话',
      summary TEXT NULL,
      created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4`);

    await pool.query(`CREATE TABLE IF NOT EXISTS messages (
      id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
      session_id BIGINT UNSIGNED NOT NULL,
      role ENUM('system','user','assistant') NOT NULL,
      content MEDIUMTEXT NOT NULL,
      tokens INT NOT NULL DEFAULT 0,
      created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      KEY idx_session (session_id, id),
      CONSTRAINT fk_messages_session FOREIGN KEY (session_id)
        REFERENCES sessions(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4`);

    await pool.query(`CREATE TABLE IF NOT EXISTS comment_analyses (
      id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
      raw_text VARCHAR(1000) NOT NULL,
      sentiment ENUM('positive','neutral','negative') NOT NULL,
      confidence DECIMAL(4,3) NOT NULL,
      aspects JSON NOT NULL,
      entities JSON NOT NULL,
      summary VARCHAR(255) NOT NULL,
      need_review TINYINT(1) NOT NULL DEFAULT 0,
      model VARCHAR(80) NOT NULL DEFAULT '',
      latency_ms INT NOT NULL DEFAULT 0,
      created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4`);

    mode = 'mysql';
    console.log(`[db] MySQL 已连接：${cfg.host}:${cfg.port}/${cfg.database}`);
  } catch (e) {
    mode = 'memory';
    console.warn('[db] MySQL 连接失败，降级为内存存储：', e.message);
  }
}

const isDb = () => mode === 'mysql';

/* ---------------- 会话 ---------------- */
async function createSession(title) {
  if (!isDb()) return mem.createSession(title);
  const t = (title || '新的对话').slice(0, 100);
  const [r] = await pool.query(
    'INSERT INTO sessions (title) VALUES (?)',
    [t]
  );
  return { id: r.insertId, title: t, summary: null };
}

async function listSessions() {
  if (!isDb()) return mem.listSessions();
  const [rows] = await pool.query(
    `SELECT s.id, s.title, s.summary, s.created_at, s.updated_at,
            (SELECT COUNT(*) FROM messages m WHERE m.session_id = s.id) AS message_count
       FROM sessions s
      ORDER BY s.updated_at DESC
      LIMIT 50`
  );
  return rows;
}

async function getSession(id) {
  if (!isDb()) return mem.getSession(id);
  const [rows] = await pool.query('SELECT * FROM sessions WHERE id = ?', [id]);
  return rows[0] || null;
}

async function renameSession(id, title) {
  if (!isDb()) return mem.renameSession(id, title);
  await pool.query('UPDATE sessions SET title = ? WHERE id = ?', [
    title.slice(0, 100),
    id
  ]);
  return getSession(id);
}

async function deleteSession(id) {
  if (!isDb()) return mem.deleteSession(id);
  await pool.query('DELETE FROM sessions WHERE id = ?', [id]);
}

/* ---------------- 消息 ---------------- */
async function getMessages(sessionId) {
  if (!isDb()) return mem.getMessages(sessionId);
  const [rows] = await pool.query(
    'SELECT id, role, content, tokens, created_at FROM messages WHERE session_id = ? ORDER BY id ASC',
    [sessionId]
  );
  return rows;
}

async function addMessage(sessionId, role, content, tokens = 0) {
  if (!isDb()) return mem.addMessage(sessionId, role, content, tokens);
  const [r] = await pool.query(
    'INSERT INTO messages (session_id, role, content, tokens) VALUES (?, ?, ?, ?)',
    [sessionId, role, content, tokens]
  );
  await pool.query('UPDATE sessions SET updated_at = NOW() WHERE id = ?', [
    sessionId
  ]);
  return { id: r.insertId, session_id: sessionId, role, content, tokens };
}

async function saveSummary(sessionId, summary) {
  if (!isDb()) return mem.saveSummary(sessionId, summary);
  await pool.query('UPDATE sessions SET summary = ? WHERE id = ?', [
    summary,
    sessionId
  ]);
}

/* ---------------- 评论分析记录 ---------------- */
async function addAnalysis(a) {
  if (!isDb()) return mem.addAnalysis(a);
  const [r] = await pool.query(
    `INSERT INTO comment_analyses
       (raw_text, sentiment, confidence, aspects, entities, summary, need_review, model, latency_ms)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    [
      a.raw_text.slice(0, 1000),
      a.sentiment,
      a.confidence,
      JSON.stringify(a.aspects),
      JSON.stringify(a.entities),
      a.summary.slice(0, 255),
      a.need_review ? 1 : 0,
      a.model || '',
      a.latency_ms || 0
    ]
  );
  return Object.assign({ id: r.insertId }, a);
}

async function listAnalyses(limit = 10) {
  if (!isDb()) return mem.listAnalyses(limit);
  const [rows] = await pool.query(
    `SELECT id, raw_text, sentiment, confidence, aspects, entities, summary,
            need_review, model, latency_ms, created_at
       FROM comment_analyses
      ORDER BY id DESC
      LIMIT ?`,
    [Number(limit)]
  );
  return rows.map((r) => ({
    id: r.id,
    raw_text: r.raw_text,
    sentiment: r.sentiment,
    confidence: Number(r.confidence),
    aspects: typeof r.aspects === 'string' ? JSON.parse(r.aspects) : r.aspects,
    entities: typeof r.entities === 'string' ? JSON.parse(r.entities) : r.entities,
    summary: r.summary,
    need_review: !!r.need_review,
    model: r.model,
    latency_ms: r.latency_ms,
    created_at: r.created_at
  }));
}

module.exports = {
  init,
  createSession,
  listSessions,
  getSession,
  renameSession,
  deleteSession,
  getMessages,
  addMessage,
  saveSummary,
  addAnalysis,
  listAnalyses,
  get mode() {
    return mode;
  }
};
