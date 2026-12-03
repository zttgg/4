# 抖音 AI 应用 —— LLM 应用设计实验

学号：24001011029　姓名：赵雨欣　班级：计算机24010班

在原有「抖音 App 界面复刻」静态页面基础上，增加 Node.js + Express 中间层，调用大语言模型 API，实现两个可演示的 AI 功能：

1. **AI 创作助手**（选题方向：基础 AI 聊天）——多轮对话、会话持久化、历史压缩、流式输出与中断、Markdown / 代码块渲染。
2. **评论情感分析**（选题方向：Harness Engineering）——把抖音评论转成结构化 JSON，包含解析、字段校验、失败重试与兜底。

## 功能清单

| 模块 | 功能 |
|---|---|
| AI 创作助手 | 多轮对话、上下文按字符预算裁剪、早期消息压缩为摘要、流式打字、停止生成、快捷提示词 |
| 会话管理 | 会话列表、新建、重命名、删除、历史消息回放 |
| 评论分析 | 批量粘贴评论逐条分析、情感/置信度/维度/实体/摘要展示、人工复核标记、原始 JSON 查看、历史记录 |
| 在线客服 | 中华美食街人设、平台切换、营业时间/招牌菜/配送范围问答、拒答演示 |
| 多平台切换 | 火山引擎方舟 / 硅基流动 / 七牛云，前端下拉框切换 |
| 工程能力 | 统一响应格式、跨域、超时控制、请求日志、错误码映射、本地模拟模式 |
| 数据持久化 | 三选一：Supabase（推荐）→ MySQL 8.0 → 内存降级 |

## 环境要求

- Node.js 24 及以上
- npm 11 及以上（也可用 cnpm / pnpm）
- **数据存储（三选一）**：
  - **Supabase**（推荐）：云端数据库，填入 `SUPABASE_URL` 和 `SUPABASE_ANON_KEY` 即可
  - MySQL 8.0：本地数据库，需 root 密码
  - 内存降级：无数据库时自动启用（数据不持久化）
- Chrome 或 Edge 浏览器
- 大模型服务：硅基流动 SiliconFlow / 火山引擎方舟 / 七牛云

## 启动步骤

```bash
# 1. 安装依赖
cd 24001011029-赵雨欣/backend
npm install

# 2. 配置环境变量（首次使用先复制模板）
copy .env.example .env

# 3. 配置数据存储（三选一）
#    方案A：Supabase（推荐）—— 填入 SUPABASE_URL 和 SUPABASE_ANON_KEY
#    方案B：MySQL —— 填入 DB_PASSWORD
#    方案C：内存 —— 什么都不填，自动降级

# 4. 建表（可选，服务启动也会自动建表）
#    Supabase：在 SQL Editor 执行 backend/sql/init.sql
#    MySQL：mysql -u root -p < sql/init.sql

# 5. 启动服务
npm start
```

浏览器访问：

- AI 创作助手：<http://localhost:8325/ai-chat.html>
- 评论分析：<http://localhost:8325/ai-analyze.html>
- 中华美食街客服：<http://localhost:8325/ai-service.html>
- Supabase 数据演示：<http://localhost:8325/supabase-demo.html>
- 首页：<http://localhost:8325/index.html>

## 配置项（backend/.env）

| 变量 | 说明 |
|---|---|
| `PORT` | 服务端口，固定 8325 |
| `LLM_API_KEY` | 默认大模型平台密钥（火山引擎方舟） |
| `LLM_BASE_URL` | 默认接口地址 |
| `LLM_MODEL` | 默认模型名 |
| `LLM_TEMPERATURE` | 采样温度，默认 0.7 |
| `LLM_MOCK` | `1` = 本地模拟（无 Key 时联调），填好 Key 后改为 `0` |
| `MAX_CONTEXT_CHARS` | 上下文预算（字符），超出后压缩早期消息 |
| **多平台切换** | |
| `PLATFORM_ark_KEY` | 火山引擎方舟 Key |
| `PLATFORM_ark_BASE_URL` | 火山引擎方舟地址 |
| `PLATFORM_ark_MODEL` | 火山引擎方舟模型 |
| `PLATFORM_siliconflow_KEY` | 硅基流动 Key（填入后即可切换） |
| `PLATFORM_qiniu_KEY` | 七牛云 Key（填入后即可切换） |
| **数据存储（三选一）** | |
| `SUPABASE_URL` | Supabase 项目 URL（如 https://xxx.supabase.co） |
| `SUPABASE_ANON_KEY` | Supabase anon public key（可公开，用于 REST API） |
| `DB_HOST` / `DB_PORT` / `DB_USER` / `DB_PASSWORD` / `DB_NAME` | MySQL 连接信息（备选方案） |

> 首次运行默认 `LLM_MOCK=1`，页面顶部会显示「本地模拟模式」提示，避免误把模拟数据当成真实模型结果。填入 `LLM_API_KEY` 后必须把 `LLM_MOCK` 改为 `0`。

## 接口一览

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health` | 健康检查（存储模式、是否模拟） |
| POST | `/api/ai/chat` | 多轮对话（非流式） |
| POST | `/api/ai/chat/stream` | 多轮对话（SSE 流式） |
| POST | `/api/ai/analyze` | 评论结构化分析 |
| GET | `/api/ai/analyses` | 分析历史 |
| GET/POST | `/api/sessions` | 会话列表 / 新建 |
| PATCH/DELETE | `/api/sessions/:id` | 重命名 / 删除 |
| GET | `/api/sessions/:id/messages` | 历史消息 |

详细请求与响应见 [backend/yuan_interface.md](backend/yuan_interface.md)。

## 数据流

```
浏览器页面 → fetch /api/ai/chat/stream
           → Express 中间层（校验 → 组装 messages → 附 Key 转发）
           → 大模型 chat/completions（SSE）
           → 逐块回传前端渲染 + 写入 messages 表
```

## 目录结构

```
24001011029-赵雨欣/
├── index.html / discover.html / live.html / message.html / profile.html ...
├── ai-chat.html          # AI 创作助手
├── ai-analyze.html       # 评论情感分析
├── css/  js/  images/
├── backend/              # 中间层
├── AGENTS.md
├── yuanlei_prompt.md
└── README.md
```

## 测试要点

- 空输入、超长输入（>4000 字）、特殊字符、连续快速发送、停止生成、网络中断；
- 使用 Apifox / curl 直接请求接口，核对 `code`、`msg`、`data`；
- 浏览器控制台可看到完整请求与响应，终端可看到发送给模型的 messages 与模型返回；
- Chrome / Edge，375 / 768 / 1440 三种视口宽度下页面自适应；
- 确认前端源码与 git 记录中不含 `LLM_API_KEY`，`backend/.env` 未被提交。

## 常见问题

**Q：终端提示「MySQL 连接失败，降级为内存存储」？**
A：检查 `.env` 中的 `DB_USER` / `DB_PASSWORD` 是否正确、MySQL 服务是否启动。内存模式可演示但重启后数据丢失。

**Q：页面提示「本地模拟模式」？**
A：`LLM_MOCK=1` 且未配置 Key。填入 `LLM_API_KEY` 并把 `LLM_MOCK` 改为 `0`，重启服务。

**Q：接口返回 code 5002？**
A：未配置 `LLM_API_KEY`。到硅基流动控制台申请后写入 `.env`。

**Q：端口被占用？**
A：`netstat -ano | findstr 8325` 找到进程并结束，或修改 `PORT`（需同步告知验收人）。
