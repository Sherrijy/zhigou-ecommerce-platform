# 前端 API 对接文档

本文面向统一前端开发，整合 `shop-service` 与 `ai-service` 两个后端接口。目标是前端只通过 nginx 统一入口访问后端。

## 1. 基础地址

开发阶段统一使用 nginx：

```env
VITE_API_BASE=http://localhost:8080
```

前端请求路径统一写成：

```text
${VITE_API_BASE}/api/shop/...
${VITE_API_BASE}/api/ai/...
```

nginx 需要代理：

```text
/api/shop/* -> shop-service:8001
/api/ai/*   -> ai-service:8002
```

## 2. 鉴权规则

用户先通过 `shop-service` 登录，拿到 JWT token。之后调用 `ai-service` 时复用同一个 token。

请求头格式：

```http
Authorization: Bearer <token>
```

token 来源：

```text
POST /api/shop/auth/login
```

返回字段：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "user": {
      "id": 25,
      "email": "demo@example.com",
      "role": "user"
    },
    "token": "jwt-token"
  }
}
```

前端建议保存：

```ts
token = response.data.token
user = response.data.user
```

## 3. Shop 账号接口

### 注册

```http
POST /api/shop/auth/register
Content-Type: application/json
```

请求体：

```json
{
  "email": "demo@example.com",
  "password": "admin123",
  "nickname": "测试用户"
}
```

注意：不要使用 `demo@shop.local`，当前邮箱校验会拒绝 `.local` 域名。

### 登录

```http
POST /api/shop/auth/login
Content-Type: application/json
```

请求体：

```json
{
  "email": "demo@example.com",
  "password": "admin123"
}
```

### 获取当前用户

```http
GET /api/shop/auth/me
Authorization: Bearer <token>
```

## 4. AI 客服接口

所有 `/api/ai/*` 接口都需要：

```http
Authorization: Bearer <token>
```

### 健康检查

```http
GET /health
```

如果 nginx 统一代理 AI，也可以额外配置：

```http
GET /api/ai/health
```

当前 `ai-service` 原生健康检查是 `/health`。

### 创建会话

```http
POST /api/ai/conversations
Authorization: Bearer <token>
```

返回：

```json
{
  "conversation_id": "uuid",
  "user_id": "25",
  "title": null,
  "status": "active",
  "created_at": "2026-06-04T13:24:09.190739",
  "updated_at": "2026-06-04T13:24:09.190745"
}
```

### 会话侧边栏列表

```http
GET /api/ai/conversations
Authorization: Bearer <token>
```

返回：

```json
[
  {
    "conversation_id": "uuid",
    "user_id": "25",
    "title": "退款一般多久到账？",
    "status": "active",
    "created_at": "...",
    "updated_at": "..."
  }
]
```

前端用途：

- 渲染左侧会话列表
- 按 `updated_at` 展示最近会话
- `title` 为空时可以显示“新会话”

### 获取单个会话

```http
GET /api/ai/conversations/{conversation_id}
Authorization: Bearer <token>
```

### 获取会话消息

```http
GET /api/ai/conversations/{conversation_id}/messages
Authorization: Bearer <token>
```

返回：

```json
[
  {
    "id": 1,
    "conversation_id": "uuid",
    "role": "user",
    "content": "退款一般多久到账？",
    "turn_number": 1,
    "metadata": null,
    "created_at": "..."
  },
  {
    "id": 2,
    "conversation_id": "uuid",
    "role": "assistant",
    "content": "退款审核通过后通常 1 到 5 个工作日到账...",
    "turn_number": 1,
    "metadata": null,
    "created_at": "..."
  }
]
```

### 流式聊天

聊天主流程使用流式接口：

```http
POST /api/ai/chat/stream
Authorization: Bearer <token>
Content-Type: application/json
Accept: text/event-stream
```

请求体：

```json
{
  "conversation_id": "uuid，可选",
  "message": "我的订单发货了吗？"
}
```

如果 `conversation_id` 为空，后端会自动创建新会话。

SSE 返回格式：

```text
event: stage
data: {"stage":"routing","detail":"Master 正在识别意图..."}

event: token
data: {"text":"您好"}

event: token
data: {"text":"，"}

event: done
data: {"conversation_id":"uuid","route":"order"}

event: error
data: {"message":"错误信息"}
```

前端处理建议：

- `stage`：展示“正在识别意图 / 正在查询订单 / 正在生成回复”等状态
- `token`：逐字追加到当前 AI 消息气泡
- `done`：结束 loading，更新当前会话 id 和 route
- `error`：结束 loading，展示错误提示

### 删除会话

```http
DELETE /api/ai/conversations/{conversation_id}
Authorization: Bearer <token>
```

返回：

```json
{
  "success": true
}
```

前端用途：

- 从侧边栏移除会话
- 如果删除的是当前会话，清空聊天窗口或切换到最近一个会话

## 5. AI route 枚举

`/api/ai/chat/stream` 的 `done` 事件会返回 `route`。

```text
order       订单
logistics   物流
after_sale  售后
faq         FAQ/通用问题
clarify     需要用户澄清
```

前端可以用它展示调试标签，也可以不展示给普通用户。

## 6. 推荐前端页面结构

### 登录页

- 调用 `/api/shop/auth/login`
- 保存 `token` 和 `user`
- 登录成功进入 AI 客服页

### AI 客服页

左侧会话栏：

- 页面加载时调用 `GET /api/ai/conversations`
- 点击会话后调用 `GET /api/ai/conversations/{id}/messages`
- 支持删除会话
- 支持新建会话

右侧聊天区：

- 展示消息列表
- 用户发送消息时调用 `POST /api/ai/chat/stream`
- 流式追加 AI 回复
- 结束后刷新会话列表，更新标题和更新时间

## 7. 前端请求封装示例

```ts
const API_BASE = import.meta.env.VITE_API_BASE;

function authHeaders() {
  const token = localStorage.getItem("token");
  return {
    Authorization: `Bearer ${token}`,
  };
}

export async function login(email: string, password: string) {
  const res = await fetch(`${API_BASE}/api/shop/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  return res.json();
}

export async function listConversations() {
  const res = await fetch(`${API_BASE}/api/ai/conversations`, {
    headers: authHeaders(),
  });
  return res.json();
}
```

## 8. 流式聊天示例

因为 `EventSource` 不方便发送 POST body 和 Authorization header，推荐使用 `fetch` 读取流。

```ts
export async function streamChat(params: {
  conversation_id?: string;
  message: string;
  onStage?: (data: any) => void;
  onToken?: (text: string) => void;
  onDone?: (data: any) => void;
  onError?: (message: string) => void;
}) {
  const res = await fetch(`${API_BASE}/api/ai/chat/stream`, {
    method: "POST",
    headers: {
      ...authHeaders(),
      "Content-Type": "application/json",
      Accept: "text/event-stream",
    },
    body: JSON.stringify({
      conversation_id: params.conversation_id,
      message: params.message,
    }),
  });

  if (!res.ok || !res.body) {
    throw new Error(`请求失败: ${res.status}`);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop() || "";

    for (const raw of events) {
      const lines = raw.split("\n");
      const event = lines.find((line) => line.startsWith("event: "))?.slice(7);
      const dataLine = lines.find((line) => line.startsWith("data: "));
      if (!event || !dataLine) continue;

      const data = JSON.parse(dataLine.slice(6));
      if (event === "stage") params.onStage?.(data);
      if (event === "token") params.onToken?.(data.text);
      if (event === "done") params.onDone?.(data);
      if (event === "error") params.onError?.(data.message);
    }
  }
}
```

## 9. nginx 代理要求

前端统一走 `http://localhost:8080` 时，nginx 必须支持：

```nginx
location /api/shop/ {
    proxy_pass http://shop-service:8001;
}

location /api/ai/ {
    proxy_pass http://ai-service:8002;
    proxy_buffering off;
    proxy_cache off;
}
```

流式接口必须关闭缓冲，否则前端可能收不到实时 token。

建议为 SSE 加上：

```nginx
proxy_http_version 1.1;
proxy_set_header Connection "";
proxy_read_timeout 3600s;
```

## 10. 当前测试账号

当前可用测试账号：

```json
{
  "email": "user@example.com",
  "password": "admin123"
}
```

管理员账号：

```json
{
  "email": "admin@example.com",
  "password": "admin123"
}
```

如果登录返回 401，可以先调用注册接口重新创建账号。
