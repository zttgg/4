# 数据库设计（yuan_database.md）

- 项目：抖音主题 LLM 应用（LLM 应用设计实验）
- 作者：24001011029 赵雨欣
- 数据库：MySQL 8.0，库名 `douyin_llm`，字符集 `utf8mb4`
- 建表脚本：[backend/sql/init.sql](file:///c:/Users/Lenovo/Desktop/高级网页四级项目/24001011029-%E8%B5%B5%E9%9B%A8%E6%AC%A3/backend/sql/init.sql)

## 1. 表关系

```
sessions (1) ──< messages (N)      会话下挂多条消息，删除会话级联删除消息
comment_analyses                    评论分析留档，独立表（不依赖会话）
```

## 2. sessions（会话表）

| 字段 | 类型 | 允许空 | 说明 |
|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | 否 | 主键 |
| title | VARCHAR(100) | 否 | 会话标题，默认「新的对话」，首条消息前 16 字 |
| summary | TEXT | 是 | 早期消息压缩后的摘要，超出 Token 预算时写入 |
| created_at | DATETIME | 否 | 创建时间，默认当前时间 |
| updated_at | DATETIME | 否 | 更新时间，消息写入时刷新 |

## 3. messages（消息表）

| 字段 | 类型 | 允许空 | 说明 |
|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | 否 | 主键 |
| session_id | BIGINT UNSIGNED | 否 | 外键 → sessions.id，`ON DELETE CASCADE` |
| role | ENUM('system','user','assistant') | 否 | 消息角色 |
| content | MEDIUMTEXT | 否 | 消息正文 |
| tokens | INT | 否 | 估算 Token（按字符数 / 1.6 估算），默认 0 |
| created_at | DATETIME | 否 | 创建时间 |

索引：`idx_session (session_id, id)`，用于按会话顺序回放历史。

## 4. comment_analyses（评论结构化分析表）

| 字段 | 类型 | 允许空 | 说明 |
|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | 否 | 主键 |
| raw_text | VARCHAR(1000) | 否 | 原始评论 |
| sentiment | ENUM('positive','neutral','negative') | 否 | 情感极性 |
| confidence | DECIMAL(4,3) | 否 | 置信度 0~1 |
| aspects | JSON | 否 | 评价维度数组，如 `["物流","包装"]` |
| entities | JSON | 否 | 实体数组，如 `[{"name":"某品牌","type":"brand"}]` |
| summary | VARCHAR(255) | 否 | 一句话摘要（≤30 字） |
| need_review | TINYINT(1) | 否 | 1 = 需要人工复核（置信度 < 0.6 或反讽） |
| model | VARCHAR(80) | 否 | 本次调用的模型名 |
| latency_ms | INT | 否 | 本次调用耗时（毫秒） |
| created_at | DATETIME | 否 | 创建时间 |

## 5. 测试数据

建表脚本内已内置：

- `sessions` 3 条：标题生成、探店脚本、舆情归纳；
- `messages` 10 条：覆盖多轮问答与中途改需求的场景；
- `comment_analyses` 8 条：覆盖 positive / neutral / negative、低置信度人工复核、实体抽取等情形。

## 6. 重建步骤

```bash
# 方式一：命令行
mysql -u root -p < backend/sql/init.sql

# 方式二：在 DataGrip / Navicat / Apifox 中整段执行 backend/sql/init.sql
```

执行后把 `backend/.env` 中的 `DB_USER`、`DB_PASSWORD` 改成本机账号，再启动服务。服务启动时会自动 `CREATE DATABASE IF NOT EXISTS` 与 `CREATE TABLE IF NOT EXISTS`，因此空库也能跑通；手工执行脚本可同时获得测试数据。

> 若本机 MySQL 未启动或密码不正确，后端会降级为内存存储（终端会打印 `[db] MySQL 连接失败，降级为内存存储`），页面仍可演示，但数据不会持久化，正式验收请确保使用 MySQL。

## 7. 变更记录

| 日期 | 变更 |
|---|---|
| 2026-12-03 | 初始化 sessions / messages / comment_analyses 三张表，写入 21 条测试数据 |
