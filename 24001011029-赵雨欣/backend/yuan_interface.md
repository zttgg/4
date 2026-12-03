# 接口文档（yuan_interface.md）

- 项目：抖音主题 LLM 应用（LLM 应用设计实验）
- 作者：24001011029 赵雨欣
- 服务地址：`http://localhost:8325`
- 统一响应格式：

```json
{ "code": 0, "msg": "ok", "data": {} }
```

`code = 0` 表示成功，非 0 表示失败：`4001` 参数错误、`4004` 资源不存在、`4040` 接口不存在、`5000` 服务/数据库异常、`5001` 大模型调用失败、`5002` 未配置 API Key。

所有接口以 `/api/` 为前缀；前端不传递、也不接触任何 API Key。

---

## 1. 健康检查

`GET /api/health`

响应：

```json
{
  "code": 0,
  "msg": "ok",
  "data": {
    "service": "douyin-llm-backend",
    "mode": "mysql",
    "mock": false,
    "model": "deepseek-ai/DeepSeek-V4-Flash",
    "time": "2026-12-03T06:12:03.757Z"
  }
}
```

- `mode`：`mysql` 表示已连数据库，`memory` 表示降级为内存存储。
- `mock`：`true` 表示本地模拟模式，未调用真实大模型。

---

## 2. 多轮对话（非流式）

`POST /api/ai/chat`

请求：

```json
{ "sessionId": 3, "content": "帮我把第 2 条标题再短一点" }
```

- `sessionId` 可省略；省略时后端自动新建会话，并在响应的 `sessionId` 中返回。
- `content` 必填，上限 4000 字。

响应：

```json
{
  "code": 0,
  "msg": "ok",
  "data": {
    "sessionId": 3,
    "reply": "## 缩短版\n1. 本地人私藏日落机位",
    "mock": false,
    "model": "deepseek-ai/DeepSeek-V4-Flash"
  }
}
```

---

## 3. 多轮对话（流式，SSE）

`POST /api/ai/chat/stream`

请求体同上。响应头 `Content-Type: text/event-stream`，事件如下：

| 事件 | data 示例 | 说明 |
|---|---|---|
| `meta` | `{"sessionId":3,"mock":false,"model":"..."}` | 首帧，返回会话 ID |
| `delta` | `{"text":"## 缩短"}` | 增量文本，逐块推送 |
| `done` | `{"sessionId":3,"reply":"完整回复","mock":false}` | 结束帧 |
| `error` | `{"code":5001,"msg":"大模型调用失败：..."}` | 出错帧 |

前端使用 `fetch` 读取 `response.body`，以 `AbortController` 实现「停止生成」。

---

## 4. 评论结构化分析

`POST /api/ai/analyze`

请求：

```json
{ "text": "物流太慢了，等了六天才到，不过衣服质量是真的好。" }
```

响应：

```json
{
  "code": 0,
  "msg": "ok",
  "data": {
    "id": 12,
    "raw_text": "物流太慢了，等了六天才到，不过衣服质量是真的好。",
    "analysis": {
      "sentiment": "neutral",
      "confidence": 0.72,
      "aspects": ["物流", "质量"],
      "entities": [],
      "summary": "物流慢但衣服质量满意",
      "need_review": false
    },
    "attempts": 1,
    "latency_ms": 1840,
    "source": "llm",
    "mock": false,
    "model": "deepseek-ai/DeepSeek-V4-Flash",
    "raw_output": "{\"sentiment\":\"neutral\",...}"
  }
}
```

- `attempts`：本次解析通过校验所用的调用次数（最多 3 次）。
- `source`：`llm` 表示模型输出通过校验，`fallback` 表示重试仍失败、返回兜底结果并标记人工复核。

---

## 5. 分析历史

`GET /api/ai/analyses?limit=10`

响应 `data` 为数组，元素结构：

```json
{
  "id": 12,
  "raw_text": "物流太慢了……",
  "sentiment": "neutral",
  "confidence": 0.72,
  "aspects": ["物流", "质量"],
  "entities": [],
  "summary": "物流慢但衣服质量满意",
  "need_review": false,
  "model": "deepseek-ai/DeepSeek-V4-Flash",
  "latency_ms": 1840,
  "created_at": "2026-12-03 14:20:11"
}
```

---

## 6. 会话管理

| 方法 | 路径 | 说明 | 请求体 |
|---|---|---|---|
| GET | `/api/sessions` | 会话列表（按更新时间倒序，最多 50 条） | - |
| POST | `/api/sessions` | 新建会话 | `{"title":"探店脚本"}` |
| PATCH | `/api/sessions/:id` | 重命名 | `{"title":"新标题"}` |
| DELETE | `/api/sessions/:id` | 删除会话（级联删除消息） | - |
| GET | `/api/sessions/:id/messages` | 历史消息回放 | - |

`GET /api/sessions` 响应示例：

```json
{
  "code": 0,
  "msg": "ok",
  "data": [
    { "id": 3, "title": "评论区舆情归纳", "summary": null, "message_count": 2, "created_at": "2026-12-02 10:05:00", "updated_at": "2026-12-02 10:09:00" }
  ]
}
```

`GET /api/sessions/3/messages` 响应示例：

```json
{
  "code": 0,
  "msg": "ok",
  "data": {
    "session": { "id": 3, "title": "评论区舆情归纳", "summary": null },
    "messages": [
      { "id": 9, "role": "user", "content": "我的视频评论区有人说……", "created_at": "2026-12-02 10:05:00" },
      { "id": 10, "role": "assistant", "content": "## 差评维度……", "created_at": "2026-12-02 10:06:10" }
    ]
  }
}
```

---

## 8. 平台切换

### 8.1 可用平台列表

`GET /api/ai/platforms`

响应 `data` 为数组：

```json
[
  { "id": "ark", "name": "火山引擎方舟（豆包）", "model": "doubao-seed-2-1-turbo-260628" }
]
```

只返回配置了 API Key 的平台。

### 8.2 多平台请求

聊天、流式聊天、评论分析、客服接口均支持 `platform` 参数：

```json
{ "content": "你好", "platform": "siliconflow" }
```

---

## 9. 中华美食街在线客服

`POST /api/ai/service`

请求体：

```json
{ "sessionId": 0, "content": "你们几点开门？", "platform": "ark" }
```

响应 `data` 与 `/api/ai/chat` 一致。使用 `SERVICE_SYSTEM` 人设，只回答营业时间、招牌菜、配送范围，其他问题礼貌拒答。

---

## 10. 错误响应示例

```json
{ "code": 4001, "msg": "content 不能为空", "data": null }
{ "code": 4004, "msg": "会话不存在", "data": null }
{ "code": 5002, "msg": "平台 siliconflow 未配置 API Key，请在 backend/.env 中填写 PLATFORM_siliconflow_KEY", "data": null }
```

---

## 11. 变更记录

| 日期 | 变更 |
|---|---|
| 2026-12-03 | 新增在线客服接口、平台列表接口、多平台切换支持 |
| 2026-12-03 | 新建接口文档：健康检查、对话（含 SSE）、评论分析、分析历史、会话管理 |
