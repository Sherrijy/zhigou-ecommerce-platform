# AI 智能客服服务

这是一个面向电商系统的 AI 客服后端服务。它负责接收用户咨询、识别意图、查询订单/物流/售后数据、检索 FAQ 知识库，并生成自然语言客服回复。

本项目统一使用 Docker / Docker Compose 运行，开发、初始化和验收命令都在容器中执行。

## 项目能力

- 提供 AI 客服 REST API 和 SSE 流式对话接口。
- 使用 JWT 识别当前用户，保证会话和业务数据按用户隔离。
- 使用 LangGraph 编排多智能体客服流程。
- 支持订单、物流、售后、FAQ、意图澄清等客服场景。
- 通过内部 HTTP 接口对接 `shop-service`。
- 使用 PostgreSQL + pgvector 保存会话、消息和 FAQ 向量数据。
- 通过 OpenAI 兼容接口调用对话模型和向量模型。

## 技术栈

| 类型 | 技术 |
|------|------|
| Web 框架 | FastAPI |
| 服务运行 | Uvicorn |
| 多智能体编排 | LangGraph |
| 模型调用 | OpenAI SDK 兼容接口 |
| 对话模型 | 通过 `MODEL_*` 环境变量配置，默认 `qwen-max` |
| 向量模型 | 通过 `EMBEDDING_*` 环境变量配置，默认 `text-embedding-v2` |
| 数据库 | PostgreSQL |
| 向量检索 | pgvector |
| ORM | SQLAlchemy |
| 外部请求 | httpx |
| 鉴权 | PyJWT |
| 配置 | `.env` / Docker Compose environment |
| 部署 | Docker / Docker Compose |

## 架构概览

```text
用户 / 前端
  -> ai-service FastAPI
  -> JWT 鉴权得到 user_id
  -> ConversationManager 创建或校验会话
  -> LangGraph Master Agent 判断意图
  -> Order / Logistics / AfterSale / FAQ 节点执行
  -> shop-service 或 pgvector 返回业务数据
  -> LLM 总结生成客服回复
  -> 保存消息并返回响应
```

分层关系：

```text
apps -> domain -> tools -> clients / infrastructure / llm
apps -> utils
utils -> infrastructure
main -> apps / domain / utils / infrastructure
```

## 目录结构

```text
ai_service/
├── main.py                         # FastAPI 应用入口
├── Dockerfile                      # ai-service 镜像构建文件
├── docker-compose.yml              # ai-service 容器编排配置
├── requirements.txt                # Python 依赖清单
├── apps/                           # API 接口层
├── domain/                         # 领域层：LangGraph 多智能体编排
├── tools/                          # 工具层：订单、物流、售后、FAQ 查询
├── clients/                        # 外部服务客户端：shop-service
├── llm/                            # 大模型调用封装
├── infrastructure/                 # 数据库、ORM、RAG、Embedding
├── utils/                          # 鉴权、会话管理等通用模块
├── scripts/                        # FAQ 初始化、验收和辅助脚本
├── tests/                          # 测试脚本
├── data/                           # FAQ 种子数据和运行数据
├── sql/                            # 数据库迁移 SQL
└── docs/                           # 项目文档
```

## 核心模块

| 模块 | 作用 |
|------|------|
| `main.py` | 加载环境变量，创建 FastAPI 应用，注册路由，启动时初始化数据库。 |
| `apps/customer_service/` | 提供 `/api/ai/*` 接口，包括会话、消息、同步聊天、流式聊天。 |
| `domain/customer_service/graph.py` | 使用 LangGraph 编排 Master Agent、订单、物流、售后、FAQ、总结节点。 |
| `domain/customer_service/prompts.py` | 保存意图路由、总结、FAQ 兜底、澄清等提示词模板。 |
| `tools/order_tools.py` | 查询订单列表、订单详情，并从用户文本中提取订单号。 |
| `tools/logistics_tools.py` | 查询物流；没有订单号时默认取用户最近订单。 |
| `tools/after_sale_tools.py` | 查询用户售后列表。 |
| `tools/faq_search.py` | 调用 pgvector 检索 FAQ。 |
| `clients/shop_client.py` | 封装 `shop-service` 内部接口调用，统一携带 `X-Internal-Token`。 |
| `llm/client.py` | 封装对话模型的同步和流式调用。 |
| `infrastructure/database.py` | 创建 PostgreSQL 连接、schema、pgvector 扩展和数据表。 |
| `infrastructure/models.py` | 定义会话、消息、FAQ 向量表。 |
| `infrastructure/rag/embedding.py` | 调用向量模型生成 Embedding。 |
| `infrastructure/rag/pgvector_store.py` | FAQ 向量库的写入、清空、搜索和统计。 |
| `utils/auth.py` | 解析 `Authorization: Bearer <token>`，得到当前用户。 |
| `utils/conversation.py` | 创建会话、保存消息、读取上下文、校验会话归属。 |

## 快速开始

下面步骤默认你已经有同级或可访问的 `shop-service` 项目，并且它的 compose 项目会创建 `shop-service_default` Docker 网络。当前 `ai-service` 的 `docker-compose.yml` 会加入这个外部网络，并通过服务名访问：

- PostgreSQL：`postgres:5432`
- shop-service：`http://shop-service:8001`

### 1. 准备 Docker

确认本机已经安装并启动 Docker Desktop，然后在本项目根目录执行：

```powershell
docker compose version
```

能看到版本号即可。

### 2. 先启动 shop-service

`ai-service` 依赖 `shop-service` 的数据库、JWT 配置和内部接口，所以要先启动 `shop-service`。

在 `shop-service` 项目目录中执行：

```powershell
docker compose up -d
```

确认 `shop-service_default` 网络存在：

```powershell
docker network ls
```

如果列表中能看到 `shop-service_default`，说明 `ai-service` 可以加入该网络。

### 3. 配置 ai-service 环境变量

在本项目根目录复制模板：

```powershell
Copy-Item .env.example .env
```

打开 `.env`，至少确认这些值：

```env
DATABASE_URL=postgresql://user:1234@postgres:5432/agent
SHOP_INTERNAL_URL=http://shop-service:8001
JWT_SECRET=your-jwt-secret-change-in-production
INTERNAL_API_TOKEN=your-internal-token-change-in-production
MODEL_API_KEY=你的对话模型Key
MODEL_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
MODEL_MODEL_NAME=qwen-max
EMBEDDING_API_KEY=你的向量模型Key
EMBEDDING_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
EMBEDDING_MODEL_NAME=text-embedding-v2
EMBEDDING_DIMENSION=1536
```

注意：

- `JWT_SECRET` 必须和 `shop-service` 一致。
- `INTERNAL_API_TOKEN` 必须和 `shop-service` 一致。
- `DATABASE_URL` 在容器内使用服务名 `postgres`，不要写 `localhost`。
- `SHOP_INTERNAL_URL` 在容器内使用服务名 `shop-service`，不要写 `localhost`。
- `.env` 包含敏感信息，不要提交。

### 4. 构建并启动 ai-service

在本项目根目录执行：

```powershell
docker compose up -d --build
```

查看容器状态：

```powershell
docker compose ps
```

查看日志：

```powershell
docker compose logs -f ai-service
```

如果启动成功，服务地址是：

```text
http://localhost:8002
```

### 5. 初始化 FAQ 向量库

服务启动后，把 `data/faq.json` 导入 PostgreSQL + pgvector：

```powershell
docker compose exec ai-service python scripts/seed_faq.py
```

成功后会输出已导入的 FAQ 数量。

如果你刚启动容器，还没确认数据库表是否创建完成，可以先看日志：

```powershell
docker compose logs ai-service
```

### 6. 检查服务是否可用

健康检查：

```powershell
curl http://localhost:8002/health
```

预期返回：

```json
{"status":"healthy","service":"ai-service"}
```

打开 API 文档：

```text
http://localhost:8002/docs
```

### 7. 获取用户 JWT

AI 接口需要使用 `shop-service` 登录后返回的 JWT。

你可以从前端登录流程中拿到 token，或者用 `shop-service` 的登录接口获取。拿到后，请求 AI 接口时放到请求头：

```text
Authorization: Bearer <shop-service 返回的 JWT>
```

### 8. 测试同步聊天

把 `<TOKEN>` 换成上一步拿到的 JWT：

```powershell
curl -X POST http://localhost:8002/api/ai/chat `
  -H "Content-Type: application/json" `
  -H "Authorization: Bearer <TOKEN>" `
  -d "{\"message\":\"我的订单发货了吗？\"}"
```

返回中会包含：

- `answer`：客服回复。
- `conversation_id`：会话 ID。
- `route`：识别出的意图路由。
- `stages`：处理阶段。

### 9. 测试流式聊天

```powershell
curl -N -X POST http://localhost:8002/api/ai/chat/stream `
  -H "Content-Type: application/json" `
  -H "Authorization: Bearer <TOKEN>" `
  -d "{\"message\":\"快递到哪里了？\"}"
```

流式接口会返回 SSE 事件：

- `stage`：当前阶段。
- `token`：模型生成片段。
- `done`：完成。
- `error`：异常。

### 10. 运行验收脚本

验收脚本会先登录 `shop-service`，再测试订单、物流、售后和兜底场景。

如果使用默认账号：

```powershell
docker compose exec ai-service python scripts/acceptance_scenarios.py
```

如果账号不同，可以传环境变量：

```powershell
docker compose exec `
  -e SHOP_URL=http://shop-service:8001 `
  -e AI_URL=http://localhost:8002 `
  -e DEMO_EMAIL=demo@shop.local `
  -e DEMO_PASSWORD=admin123 `
  ai-service python scripts/acceptance_scenarios.py
```

## 常用容器命令

启动：

```powershell
docker compose up -d
```

重新构建并启动：

```powershell
docker compose up -d --build
```

查看状态：

```powershell
docker compose ps
```

查看日志：

```powershell
docker compose logs -f ai-service
```

导入 FAQ：

```powershell
docker compose exec ai-service python scripts/seed_faq.py
```

进入容器：

```powershell
docker compose exec ai-service bash
```

停止：

```powershell
docker compose down
```

## API 概览

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/health` | 健康检查。 |
| `POST` | `/api/ai/conversations` | 创建会话，需要 JWT。 |
| `GET` | `/api/ai/conversations` | 查询当前用户会话列表。 |
| `GET` | `/api/ai/conversations/{conversation_id}` | 查询单个会话。 |
| `GET` | `/api/ai/conversations/{conversation_id}/messages` | 查询会话消息历史。 |
| `DELETE` | `/api/ai/conversations/{conversation_id}` | 删除会话。 |
| `POST` | `/api/ai/chat` | 同步聊天。 |
| `POST` | `/api/ai/chat/stream` | SSE 流式聊天。 |

## 对话路由

Master Agent 会把用户问题路由到以下能力：

| 路由 | 含义 |
|------|------|
| `order` | 订单状态、是否发货、订单详情。 |
| `logistics` | 快递、物流进度、送达情况。 |
| `after_sale` | 退款、退货、换货、售后进度。 |
| `clarify` | 用户意图模糊，需要追问。 |
| `faq` | 通用政策咨询、问候或兜底问题。 |

## 数据库

AI 服务使用 PostgreSQL 的 `customer_service` schema 保存自身数据。

| 表 | 用途 |
|----|------|
| `customer_service.conversations` | 保存会话。 |
| `customer_service.messages` | 保存用户和 AI 消息。 |
| `customer_service.faq_embeddings` | 保存 FAQ 文本、答案、metadata 和 embedding 向量。 |

应用启动时会创建 schema、pgvector 扩展和 ORM 表。

## 环境变量

| 变量 | 说明 |
|------|------|
| `DATABASE_URL` | PostgreSQL 连接地址，容器内默认 `postgresql://user:1234@postgres:5432/agent`。 |
| `SHOP_INTERNAL_URL` | shop-service 地址，容器内默认 `http://shop-service:8001`。 |
| `JWT_SECRET` | JWT 解码密钥，必须与 shop-service 一致。 |
| `INTERNAL_API_TOKEN` | 调用 shop-service 内部接口的 token，必须与 shop-service 一致。 |
| `MODEL_API_KEY` | 对话模型 API Key。 |
| `MODEL_BASE_URL` | 对话模型 OpenAI 兼容接口地址。 |
| `MODEL_MODEL_NAME` | 对话模型名称。 |
| `MODEL_TIMEOUT` | 对话模型超时时间。 |
| `MODEL_MAX_RETRIES` | 对话模型最大重试次数。 |
| `EMBEDDING_API_KEY` | 向量模型 API Key。 |
| `EMBEDDING_BASE_URL` | 向量模型 OpenAI 兼容接口地址。 |
| `EMBEDDING_MODEL_NAME` | 向量模型名称。 |
| `EMBEDDING_DIMENSION` | 向量维度，需要与模型输出一致。 |
| `EMBEDDING_TIMEOUT` | 向量模型超时时间。 |
| `EMBEDDING_MAX_RETRIES` | 向量模型最大重试次数。 |
| `CONVERSATION_MAX_CONTEXT_TURNS` | 注入模型的最近对话轮数。 |
| `API_PORT` | 容器内服务端口，默认 8002。 |

## 与 shop-service 的关系

AI 服务不会信任前端传入的 `user_id`，只从 JWT 中解析用户身份。

调用 shop-service 时使用：

```text
X-Internal-Token: <INTERNAL_API_TOKEN>
```

当前内部接口映射：

| 用途 | 接口 |
|------|------|
| 订单列表 | `GET /api/shop/internal/orders` |
| 订单详情 | `GET /api/shop/internal/orders/{id}` |
| 物流 | `GET /api/shop/internal/logistics` |
| 售后 | `GET /api/shop/internal/after-sales` |
| 商品搜索 | `GET /api/shop/internal/products/search` |

## 故障排查

### 找不到 `shop-service_default` 网络

说明 `shop-service` 还没启动，或 compose 项目名不是 `shop-service`。

先启动 `shop-service`：

```powershell
docker compose up -d
```

如果网络名不是 `shop-service_default`，需要修改本项目 `docker-compose.yml` 中的外部网络名。

### ai-service 连不上数据库

检查 `.env`：

```env
DATABASE_URL=postgresql://user:1234@postgres:5432/agent
```

容器内不要使用 `localhost` 连接数据库。

### ai-service 连不上 shop-service

检查 `.env`：

```env
SHOP_INTERNAL_URL=http://shop-service:8001
```

容器内不要使用 `localhost:8001` 连接 shop-service。

### JWT 校验失败

确认 `JWT_SECRET` 与 `shop-service` 完全一致。

### 内部接口返回未授权

确认 `INTERNAL_API_TOKEN` 与 `shop-service` 完全一致。

### FAQ 检索不可用

先确认服务已启动，再执行：

```powershell
docker compose exec ai-service python scripts/seed_faq.py
```

如果向量维度报错，确认：

```env
EMBEDDING_MODEL_NAME=text-embedding-v2
EMBEDDING_DIMENSION=1536
```

## 运行数据与缓存

以下内容属于运行数据或缓存，不参与代码结构设计：

```text
venv/
__pycache__/
data/chroma/
data/conversations.db
*.pyc
*.log
.pytest_cache/
```

这些路径已在 `.gitignore` 或 `.dockerignore` 中忽略。
