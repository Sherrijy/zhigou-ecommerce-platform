# AI 智能客服服务实现与测试报告

## 1. 实现

### 1.1 开发环境

本项目为电商平台的 AI 客服服务，作为独立后端服务与 `shop-service` 协同工作。AI 服务负责理解用户问题、编排多智能体流程、调用电商内部接口获取实时业务数据，并生成自然语言回答。

主要开发与运行环境如下：

| 类型 | 内容 |
|---|---|
| 后端框架 | FastAPI |
| 智能体编排 | LangGraph |
| 模型调用 | OpenAI 兼容 API，默认对接 Qwen/DashScope |
| 数据库 | PostgreSQL + pgvector |
| ORM | SQLAlchemy |
| HTTP 客户端 | httpx / requests |
| 鉴权 | JWT + Bearer Token |
| 容器化 | Docker / Docker Compose |
| 服务端口 | ai-service: 8002，shop-service: 8001，nginx 统一入口: 8080 |

项目统一使用 Docker / Docker Compose 运行，Docker 镜像基于 `python:3.11-slim` 构建，以匹配当前依赖版本。

### 1.2 总体架构

系统采用前端统一入口、后端服务拆分的方式。前端通过 nginx 访问两个后端服务：

```text
用户浏览器 / 前端
       │
       ▼
Nginx 统一入口
       │
       ├── /api/shop/* -> shop-service
       │
       └── /api/ai/*   -> ai-service
```

`shop-service` 负责电商业务，包括用户、商品、订单、物流、售后等数据。`ai-service` 负责 AI 客服会话、意图识别、工具调用、FAQ 检索和回答生成。

业务数据的边界设计为：AI 客服不直接查询订单、物流、售后、商品等电商业务表，而是通过 `shop-service` 暴露的内部接口获取实时数据。AI 服务自身只维护会话、消息和 FAQ 向量数据。

### 1.3 代码结构说明

项目主要目录结构如下：

```text
ai_service
├── main.py                         # FastAPI 应用入口
├── apps/                           # API 接口层
│   └── customer_service/           # AI 客服路由
├── domain/                         # 领域编排层
│   └── customer_service/           # LangGraph 多智能体流程
├── tools/                          # 工具层，封装订单/物流/售后/FAQ 查询
├── clients/                        # 外部服务客户端
│   └── shop_client.py              # shop-service 内部接口客户端
├── llm/                            # 大模型调用封装
├── infrastructure/                 # 数据库、ORM、RAG、pgvector
├── utils/                          # 鉴权、会话管理等通用工具
├── scripts/                        # 初始化和验收脚本
├── data/                           # FAQ 种子数据
├── sql/                            # 数据库迁移脚本
└── docs/                           # 项目文档
```

各层职责如下：

| 层级 | 主要文件 | 职责 |
|---|---|---|
| 应用入口 | `main.py` | 加载配置、创建 FastAPI 应用、注册路由、初始化数据库 |
| API 层 | `apps/customer_service/__init__.py` | 提供会话、消息、同步聊天、流式聊天、删除会话等接口 |
| 领域层 | `domain/customer_service/graph.py` | 使用 LangGraph 编排 Master Agent 和子 Agent |
| 工具层 | `tools/*.py` | 封装订单、物流、售后、FAQ 查询函数 |
| 外部客户端 | `clients/shop_client.py` | 调用 shop-service 内部接口 |
| 模型层 | `llm/client.py` | 封装同步和流式大模型调用 |
| 数据层 | `infrastructure/*` | 管理 PostgreSQL、pgvector、会话表和 FAQ 向量表 |
| 通用能力 | `utils/auth.py`、`utils/conversation.py` | JWT 鉴权、会话持久化、上下文管理 |

### 1.4 核心业务流程

用户发送消息后，AI 服务执行以下流程：

```text
前端发送消息
  -> ai-service 校验 JWT
  -> 创建或校验 conversation_id
  -> 保存用户消息
  -> 读取最近上下文
  -> Master Agent 判断意图
  -> 路由到订单/物流/售后/FAQ/澄清节点
  -> 子 Agent 调用 shop-service 内部接口或 FAQ 向量检索
  -> 大模型汇总生成自然语言回复
  -> 保存 AI 回复
  -> 返回同步结果或 SSE 流式事件
```

当前支持的路由类型包括：

| route | 含义 |
|---|---|
| `order` | 订单查询 |
| `logistics` | 物流查询 |
| `after_sale` | 售后查询 |
| `faq` | FAQ 或通用问题 |
| `clarify` | 意图不明确，需要用户补充 |

### 1.5 核心代码片段

FastAPI 应用入口负责装配服务实例和路由：

```python
app = FastAPI(
    title="AI 智能客服服务",
    version="2.0.0",
    description="LangGraph 多智能体客服，对接 shop-service",
)

conversation_manager = ConversationManager(
    max_context_turns=int(os.getenv("CONVERSATION_MAX_CONTEXT_TURNS", "5"))
)
agent_graph = MultiAgentGraph(conversation_manager)
set_instances(conversation_manager, agent_graph)

app.include_router(customer_service_router)
```

LangGraph 中的核心节点包括 Master 路由节点和多个子 Agent：

```python
g.add_node("master_route", self._master_route)
g.add_node("order_agent", self._order_agent)
g.add_node("logistics_agent", self._logistics_agent)
g.add_node("after_sale_agent", self._after_sale_agent)
g.add_node("clarify", self._clarify_node)
g.add_node("faq_node", self._faq_node)
g.add_node("summarize", self._summarize)
```

Master Agent 根据模型输出或关键词规则确定路由：

```python
def _normalize_route(text: str) -> str:
    t = (text or "").strip().lower()
    for key in ("order", "logistics", "after_sale", "clarify", "faq"):
        if key in t:
            return key
    if "售后" in text or "退货" in text or "退款" in text:
        return "after_sale"
    if "物流" in text or "快递" in text:
        return "logistics"
    if "订单" in text:
        return "order"
    return "faq"
```

AI 服务通过 shop-service 内部接口获取业务数据：

```python
class ShopInternalClient:
    def __init__(self, timeout: float = 5.0):
        self._client = httpx.Client(timeout=timeout)
        self._headers = {"X-Internal-Token": INTERNAL_TOKEN}

    def get_orders(self, user_id: int, page: int = 1, size: int = 20) -> dict:
        return self._get("/orders", {"user_id": user_id, "page": page, "size": size})
```

流式聊天接口使用 SSE 返回阶段事件和 token 片段：

```text
event: stage
data: {"stage":"routing","detail":"Master 正在识别意图..."}

event: token
data: {"text":"您好"}

event: done
data: {"conversation_id":"uuid","route":"order"}
```

### 1.6 重要配置

Docker Compose 中，AI 服务加入 `shop-service` 的 Docker 网络，从而可通过服务名访问 Postgres 和 shop-service：

```yaml
environment:
  - DATABASE_URL=${DATABASE_URL:-postgresql://user:1234@postgres:5432/agent}
  - SHOP_INTERNAL_URL=${SHOP_INTERNAL_URL:-http://shop-service:8001}

networks:
  shop-service-net:
    external: true
    name: shop-service_default
```

nginx 统一入口建议配置如下：

```nginx
location /api/shop/ {
    proxy_pass http://shop-service:8001;
}

location /api/ai/ {
    proxy_pass http://ai-service:8002;
    proxy_buffering off;
    proxy_cache off;
    proxy_http_version 1.1;
    proxy_set_header Connection "";
    proxy_read_timeout 3600s;
}
```

如果 nginx 运行在容器中但通过宿主机端口访问 AI 服务，也可以使用：

```nginx
proxy_pass http://host.docker.internal:8002;
```

注意 `proxy_pass` 末尾不要加 `/`，否则 nginx 会剥离 `/api/ai/` 前缀，导致后端收到错误路径。

### 1.7 数据库设计

AI 服务使用 PostgreSQL 的 `customer_service` schema 保存自身数据：

| 表 | 用途 |
|---|---|
| `customer_service.conversations` | 保存会话 |
| `customer_service.messages` | 保存用户和 AI 消息 |
| `customer_service.faq_embeddings` | 保存 FAQ 向量数据 |

电商业务数据仍归 `shop-service` 管理，AI 服务不直接访问订单、物流、售后和商品业务表。

## 2. 测试

### 2.1 测试目标

测试目标包括：

1. 验证 AI 服务可正常启动并响应健康检查。
2. 验证 JWT 鉴权链路可用。
3. 验证会话创建、查询、消息列表和删除接口可用。
4. 验证同步聊天和流式聊天接口可用。
5. 验证 AI 服务可以通过内部接口调用 shop-service。
6. 验证 nginx 统一入口可以转发 `/api/shop/*` 和 `/api/ai/*`。
7. 验证数据库初始化、会话表和 FAQ 向量表可正常创建。

### 2.2 测试用例

| 编号 | 测试项 | 请求或操作 | 预期结果 |
|---|---|---|---|
| T01 | 健康检查 | `GET /health` | 返回 `status=healthy` |
| T02 | shop 登录 | `POST /api/shop/auth/login` | 返回用户信息和 JWT token |
| T03 | AI 鉴权 | 使用 shop token 调 AI 接口 | 鉴权通过 |
| T04 | 创建会话 | `POST /api/ai/conversations` | 返回 `conversation_id` |
| T05 | 会话列表 | `GET /api/ai/conversations` | 返回当前用户会话数组 |
| T06 | 会话详情 | `GET /api/ai/conversations/{id}` | 返回指定会话信息 |
| T07 | 消息列表 | `GET /api/ai/conversations/{id}/messages` | 返回消息数组 |
| T08 | 同步聊天 | `POST /api/ai/chat` | 返回 `answer`、`route`、`stages` |
| T09 | 流式聊天 | `POST /api/ai/chat/stream` | 返回 SSE 的 `stage/token/done` 事件 |
| T10 | 删除会话 | `DELETE /api/ai/conversations/{id}` | 返回 `success=true` |
| T11 | nginx 转发 shop | `POST /api/shop/auth/login` | nginx 正常转发到 shop-service |
| T12 | nginx 转发 AI | `POST /api/ai/conversations` | nginx 正常转发到 ai-service |
| T13 | FAQ 初始化 | 执行 `scripts/seed_faq.py` | FAQ 数据写入 pgvector |

### 2.3 测试数据

测试账号使用合法邮箱格式，例如：

```json
{
  "email": "demo@example.com",
  "password": "demo123"
}
```

注意：`demo@shop.local` 会被当前邮箱校验规则拒绝，因为 `.local` 属于保留域名。

AI 聊天测试问题示例：

```text
退款一般多久到账？
我的订单发货了吗？
快递到哪里了？
我想申请退货
优惠券为什么不能使用？
```

FAQ 种子数据位于：

```text
data/faq.json
data/mock_customer_service_faq.json
```

### 2.4 测试结果

已完成的测试情况如下：

| 测试项 | 结果 | 说明 |
|---|---|---|
| Python 核心源码语法检查 | 通过 | 对入口、API、领域、工具、数据库、RAG、LLM 等核心源码执行 `py_compile`，无语法错误 |
| `GET /health` | 通过 | AI 服务返回 `healthy` |
| shop-service 健康检查 | 通过 | shop-service 返回 `healthy` |
| shop 注册/登录 | 通过 | 使用合法邮箱注册并登录后可获取 JWT |
| Swagger Bearer 鉴权 | 通过 | 改为标准 HTTPBearer 后，Swagger 可通过 Authorize 按钮携带 token |
| 会话接口 | 修复中/需复测 | 曾出现 `relation "conversations" does not exist`，已修复模型 schema 配置，需重建容器并初始化表后复测 |
| nginx `/api/shop/*` | 通过/需保持配置 | 重启 nginx 后 shop 代理恢复 |
| nginx `/api/ai/*` | 需配置后复测 | 需要确认 `proxy_pass` 不剥离 `/api/ai/` 前缀 |
| 流式聊天 | 单端口测试通过 | 直接访问 `8002` 时可收到 SSE 事件；统一 nginx 入口需关闭缓冲后复测 |

### 2.5 发现的问题及修复情况

#### 问题 1：Swagger 手填 Authorization 不生效

现象：

Swagger 页面中填写 `Authorization` header 后，生成的 curl 未包含：

```http
Authorization: Bearer <token>
```

接口返回：

```json
{
  "detail": [
    {
      "loc": ["header", "Authorization"],
      "msg": "Field required"
    }
  ]
}
```

原因：

原实现将 `Authorization` 作为普通 Header 参数声明，Swagger UI 对该字段处理不稳定。

修复：

将鉴权依赖改为 FastAPI 标准 `HTTPBearer`：

```python
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer_scheme = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    return extract_user_from_token(f"Bearer {credentials.credentials}")
```

修复后，Swagger 页面显示 `Authorize` 按钮，并可统一携带 Bearer token。

#### 问题 2：`demo@shop.local` 登录参数校验失败

现象：

调用 shop-service 登录接口时返回 422，提示邮箱不合法。

原因：

`.local` 属于特殊用途或保留域名，当前邮箱校验器不接受该域名。

修复：

测试账号改用标准邮箱格式：

```text
demo@example.com
```

#### 问题 3：nginx 返回 502

现象：

访问 `http://localhost:8080/api/shop/auth/login` 时返回 502，但直连 `http://localhost:8001` 正常。

原因：

nginx 代理层与后端 shop-service 的连接状态异常，可能与启动顺序、容器网络或上游连接有关。

修复：

重启 nginx 后恢复。后续建议为 nginx 配置合理的依赖关系和健康检查，并确保 upstream 地址稳定。

#### 问题 4：nginx 代理 AI 时路径被错误改写

现象：

`/api/ai/conversations` 经过 nginx 后返回 404。

原因：

nginx 配置中：

```nginx
proxy_pass http://host.docker.internal:8002/;
```

末尾的 `/` 会剥离 `/api/ai/` 前缀，导致后端收到 `/conversations`，而不是 `/api/ai/conversations`。

修复：

将配置改为：

```nginx
proxy_pass http://host.docker.internal:8002;
```

或在容器网络中使用：

```nginx
proxy_pass http://ai-service:8002;
```

#### 问题 5：会话表不存在

现象：

AI 会话接口报错：

```text
psycopg2.errors.UndefinedTable: relation "conversations" does not exist
```

原因：

模型定义曾被改成无 schema 的写法，SQLAlchemy 查询 `public.conversations`；同时数据库中未创建对应表。项目设计中 AI 表应位于 `customer_service` schema。

修复：

将 ORM 模型统一改回 PostgreSQL schema 版本：

```python
SCHEMA = "customer_service"

class Conversation(Base):
    __tablename__ = "conversations"
    __table_args__ = {"schema": SCHEMA}
```

并在数据库初始化时创建 schema、pgvector 扩展和表：

```python
def create_tables(self):
    self.ensure_schema()
    self.ensure_extensions()
    Base.metadata.create_all(self._engine)
```

重建容器后执行：

```powershell
docker compose exec ai-service python -c "from infrastructure.database import init_database; init_database(); print('ok')"
```

#### 问题 6：Docker 构建依赖安装失败

现象：

Docker 构建在以下步骤失败：

```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```

原因：

原 Dockerfile 使用 `python:3.10-slim`，而本地运行环境和部分新依赖更适配 Python 3.11。

修复：

将 Docker 基础镜像改为：

```dockerfile
FROM python:3.11-slim
```

并在安装依赖前升级 pip：

```dockerfile
RUN python -m pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt
```

### 2.6 测试结论

当前项目的核心架构和主要接口已经具备完整闭环：用户通过 shop-service 登录获取 JWT，前端携带 token 调用 ai-service，AI 服务完成会话管理、意图识别、内部接口调用和自然语言回答生成。

测试过程中发现的问题主要集中在三类：

1. 环境配置问题，例如 Docker Python 版本、Docker 网络和数据库初始化。
2. 代理配置问题，例如 nginx 502、`proxy_pass` 路径改写和 SSE 缓冲。
3. 鉴权接入问题，例如 Swagger 中 Bearer token 的传递方式。

上述问题均已给出修复方案，其中代码层面已完成 `HTTPBearer` 鉴权、PostgreSQL schema 模型、Dockerfile Python 版本和 FAQ 建表能力的修复。后续需要在重建容器、执行数据库初始化、重启 nginx 后，对统一入口 `http://localhost:8080` 下的 `/api/shop/*` 和 `/api/ai/*` 进行完整回归测试。
