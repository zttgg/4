# AGENTS.md —— 项目规则（AI 协作约定）

> 本文件约束人与 AI 在本仓库中的所有改动，优先级高于个人习惯。
> 项目：抖音主题 LLM 应用 · 高级网页设计 I 四级项目
> 作者：24001011029 赵雨欣

## 1. 项目定位

在既有抖音 App 界面复刻（静态页面）基础上，增加前后端分离的 AI 能力：AI 创作助手（多轮对话）与评论情感分析（结构化 JSON 输出）。选题属于「Harness Engineering + 基础 AI 聊天」方向。

## 2. 目录约定

```
24001011029-赵雨欣/
├── *.html              # 前端页面（原生 HTML，根目录平铺）
├── css/                # common.css 变量与外壳、app.css 组件、pages.css 页面、ai.css AI 页
├── js/                 # markdown.js 渲染、api.js 请求封装、ai-chat.js / ai-analyze.js 业务
├── images/             # 图片与图标
├── backend/            # Node.js + Express 中间层（禁止被前端直接访问）
│   ├── server.js       # 入口：静态托管、日志、健康检查、路由挂载
│   ├── db.js           # MySQL 连接池与数据读写（不可用时降级内存）
│   ├── llm.js          # chat/completions 调用（普通 + 流式）
│   ├── harness.js      # 结构化输出解析、校验、重试、兜底
│   ├── prompts.js      # 系统提示词与少样本
│   ├── routes/         # ai.js、sessions.js
│   ├── sql/init.sql    # 建表与测试数据
│   ├── .env            # 密钥与配置（不入库）
│   ├── yuan_interface.md
│   └── yuan_database.md
├── yuanlei_prompt.md   # AI 开发指令记录
└── README.md
```

## 3. 技术约束

- 前端只允许原生 HTML / CSS / JavaScript，**禁止**引入 Vue、React、Tailwind、jQuery 等框架，**禁止**任何 CDN 外链；Markdown 渲染自行实现（`js/markdown.js`）。
- 后端只使用 Node.js 24+ 与 Express，配置由 `dotenv` 读取，数据库使用 MySQL 8.0（`mysql2`）。
- 后端端口固定 `8325`，前端页面由 `express.static` 托管，接口统一以 `/api/` 为前缀。
- 接口返回统一为 `{ code, msg, data }`，`code = 0` 成功。

## 4. 安全红线

- API Key、数据库密码只能出现在 `backend/.env`，禁止写入代码、前端、注释、提交记录、截图说明。
- `.env` 必须被 `.gitignore` 排除；`/backend` 路径由服务端拦截，不通过静态托管暴露。
- 前端任何位置不得出现 `Authorization` 头或密钥变量。
- 模型输出一律视为不可信输入：后端必须做 JSON 解析、字段与类型校验，前端渲染 Markdown 前必须先转义 HTML。

## 5. 编码规范

- 中文注释用于解释「为什么」，不写无信息量的注释；每个文件顶部写明职责与作者。
- 命名：DOM id 用 kebab-case，CSS 类沿用 `ai-` / `dy-` 前缀，后端函数用 camelCase。
- 所有前端请求与响应必须打印到浏览器控制台（`console.log` / `console.error`）；后端必须打印请求日志与发送给模型的 messages。
- 新增页面必须在 `index.html` 加入口，任意页面互跳不超过两次点击。

## 6. 文档与留证

- 接口变更 → 追加到 `backend/yuan_interface.md`。
- 表结构变更 → 追加到 `backend/yuan_database.md` 并更新 `backend/sql/init.sql`。
- 每次向 AI 发出开发指令 → 追加到 `yuanlei_prompt.md`：`时间 | 提示词全文 | 大模型名称`。
- 提示词改动 → 在 `yuanlei_prompt.md` 记录改动前后差异与效果结论（不少于 100 字）。

## 7. 验收自查

- [ ] 前端源码与 git 记录中没有 Key
- [ ] `backend/.env` 未提交
- [ ] 空输入、超长输入、连续快速发送、超时均有处理
- [ ] 会话可创建、重命名、删除、回放
- [ ] 评论分析的失败重试与兜底可演示
- [ ] Chrome / Edge 与多视口下页面正常
