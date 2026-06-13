# AI 客服服务接入 shop-service 开发指南

## 1. 架构概览

```
用户浏览器
    │ POST /api/ai/chat/stream
    │ Authorization: Bearer <user_jwt>
    ▼
ai-service (:8002)
    │ ① JWT 解码 → user_id
    │ ② LangGraph 路由 → Sub-Agent
    │ ③ 调用 shop 内部接口（X-Internal-Token + user_id）
    ▼
shop-service (:8001)
    │ GET /api/shop/internal/orders?user_id=...
    ▼
返回 { code, message, data }
```

**核心原则：** `user_id` 必须由 AI 服务从 JWT 解码，禁止前端传入。

---

## 2. 实现位置（本项目）

| 模块 | 路径 |
|------|------|
| JWT 解码 | `utils/auth.py` |
| Shop 客户端 | `clients/shop_client.py` |
| 多智能体 | `domain/customer_service/graph.py` |
| API | `apps/customer_service/__init__.py` |

---

## 3. 环境变量

| 变量 | 说明 | 示例 |
|------|------|------|
| `JWT_SECRET` | 与 shop 相同 | `your-jwt-secret-change-in-production` |
| `INTERNAL_API_TOKEN` | 内部接口 Token | `your-internal-token-change-in-production` |
| `SHOP_INTERNAL_URL` | shop 根地址（无路径后缀） | `http://localhost:8001` |
| `DATABASE_URL` | Postgres（含 customer_service schema） | `postgresql://user:1234@localhost:5432/agent` |
| `API_PORT` | AI 服务端口 | `8002` |

---

## 4. 内部接口映射

| 用途 | 端点 | 参数 |
|------|------|------|
| 订单列表 | `GET /api/shop/internal/orders` | `user_id`, `page`, `size` |
| 订单详情 | `GET /api/shop/internal/orders/{id}` | path `id` |
| 物流 | `GET /api/shop/internal/logistics` | `order_id` |
| 售后 | `GET /api/shop/internal/after-sales` | `user_id`, `page`, `size` |
| 商品搜索 | `GET /api/shop/internal/products/search` | `keyword`, `page`, `size` |

请求头: `X-Internal-Token: <INTERNAL_API_TOKEN>`

响应格式:

```json
{ "code": 0, "message": "success", "data": { ... } }
```

---

## 5. Docker（独立 compose）

```yaml
# ai_service/docker-compose.yml
ports: "8002:8002"
SHOP_INTERNAL_URL: http://host.docker.internal:8001
```

---

## 6. 安全注意事项

| 规则 | 说明 |
|------|------|
| 禁止前端传 user_id | 仅从 JWT 解析 |
| 共享 JWT_SECRET | 与 shop-service 一致 |
| X-Internal-Token | 不暴露给公网 |
| 调用失败降级 | FAQ → 友好提示，服务不崩溃 |
