# Shop Service - 电商平台后端服务

电商平台核心后端服务，提供完整的商品管理、订单处理、用户认证、物流和售后功能。

## 一、技术栈

| 类别 | 技术选型 | 版本 | 说明 |
|------|----------|------|------|
| **编程语言** | Python | 3.10+ | 异步编程支持 |
| **Web框架** | FastAPI | 最新 | 高性能异步 Web 框架，自动 OpenAPI 文档 |
| **数据库** | PostgreSQL | 16 | 关系型数据库，支持 pgvector 向量扩展 |
| **数据库驱动** | psycopg2-binary | 最新 | PostgreSQL 连接驱动，内置连接池 |
| **缓存** | Redis | 7.x | 缓存热门商品、商品详情、分类树 |
| **定时任务** | APScheduler | 3.x | 进程内调度器，零外部依赖 |
| **认证** | PyJWT + bcrypt | 最新 | JWT 无状态认证，密码哈希加密 |
| **容器化** | Docker Compose | 3.8 | 完整服务编排（nginx + shop + postgres + redis） |
| **反向代理** | Nginx | Alpine | 统一入口、路径路由、CORS |

## 二、快速开始

### 2.1 环境要求

- Docker & Docker Compose
- 端口 8080（Nginx）、5432（PostgreSQL）、6379（Redis）未被占用

### 2.2 启动服务

```bash
# 1. 进入项目根目录
cd e:\code\trae\shop-service

# 2. 启动所有服务
docker-compose up -d

# 3. 查看服务状态
docker-compose ps

# 4. 查看日志
docker-compose logs -f shop-service
```

### 2.3 访问服务

| 服务 | 地址 | 说明 |
|------|------|------|
| **API 服务** | http://localhost:8080/api/shop | Nginx 代理入口 |
| **OpenAPI 文档** | http://localhost:8001/docs | FastAPI 自动生成的 Swagger 文档 |
| **健康检查** | http://localhost:8080/health | 服务健康状态 |

### 2.4 默认账号

| 角色 | 邮箱 | 密码 |
|------|------|------|
| **管理员** | admin@example.com | admin123 |

user@example.com  admin123

---

## 三、项目目录结构

```
shop-service/
├── .trae/                          # Trae IDE 配置目录
│   └── specs/                      # 规格文档
├── docs/                           # 项目文档
│   ├── SDD开发实操指南.md
│   ├── shop_serviceAPI文档.md
│   ├── 技术设计方案_v2.md
│   └── 需求设计文档_v2.md
├── nginx/                          # Nginx 配置
│   └── nginx.conf                  # 反向代理配置
├── shop-service/                   # 主应用代码目录
│   ├── apps/                       # API 路由层
│   │   ├── auth/                   # 认证模块（注册/登录/登出）
│   │   │   ├── __init__.py
│   │   │   ├── dependencies.py     # JWT 认证依赖注入
│   │   │   ├── routes.py           # 认证路由
│   │   │   └── service.py          # 认证业务逻辑
│   │   ├── b_end/                  # B 端（管理端）接口
│   │   │   ├── __init__.py
│   │   │   ├── routes.py
│   │   │   ├── categories/         # 分类管理
│   │   │   ├── orders/             # 订单管理
│   │   │   └── products/           # 商品管理
│   │   ├── c_end/                  # C 端（用户端）接口
│   │   │   ├── __init__.py
│   │   │   ├── routes.py
│   │   │   ├── after_sales/        # 售后申请
│   │   │   ├── cart/               # 购物车
│   │   │   ├── categories/         # 分类浏览
│   │   │   ├── logistics/          # 物流查询
│   │   │   ├── orders/             # 订单操作
│   │   │   └── products/           # 商品浏览
│   │   └── internal/               # 内部接口（供 AI 客服调用）
│   │       ├── __init__.py
│   │       ├── routes.py
│   │       ├── after_sales/
│   │       ├── logistics/
│   │       ├── orders/
│   │       ├── products/
│   │       └── users/
│   ├── common/                     # 公共工具模块
│   │   ├── __init__.py
│   │   ├── cache/                  # 缓存服务
│   │   │   ├── __init__.py
│   │   │   └── service.py
│   │   ├── exceptions.py           # 自定义异常类
│   │   └── logger.py               # 日志配置
│   ├── data/                       # 模拟数据
│   │   ├── demo_categories.json
│   │   └── demo_products.json
│   ├── domain/                     # 业务领域层（核心业务逻辑）
│   │   ├── __init__.py
│   │   ├── after_sales/            # 售后领域
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   └── service.py
│   │   ├── cart/                   # 购物车领域
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   └── service.py
│   │   ├── categories/             # 分类领域
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   └── service.py
│   │   ├── logistics/              # 物流领域
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   └── service.py
│   │   ├── orders/                 # 订单领域
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   └── service.py
│   │   ├── payments/               # 支付领域
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   └── service.py
│   │   ├── products/               # 商品领域
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   └── service.py
│   │   └── users/                  # 用户领域
│   │       ├── __init__.py
│   │       ├── models.py
│   │       └── service.py
│   ├── infrastructure/             # 基础设施层
│   │   ├── __init__.py
│   │   ├── database.py             # PostgreSQL 连接池
│   │   ├── redis_client.py         # Redis 客户端
│   │   └── scheduler.py            # APScheduler 定时任务
│   ├── tests/                      # 测试目录
│   │   └── test_order_flow.py
│   ├── main.py                     # FastAPI 入口文件
│   ├── requirements.txt            # Python 依赖
│   └── Dockerfile                  # 应用 Docker 镜像
├── .dockerignore
├── .env                            # 环境变量
├── docker-compose.yml              # Docker Compose 编排
└── init.sql                        # 数据库初始化脚本
```

---

## 四、架构设计

### 4.1 整体架构

```
                    ┌─────────────┐
                    │   浏览器/    │
                    │  React 前端  │
                    └──────┬──────┘
                           │ HTTP
                           ▼
              ┌──────────────────────┐
              │   Nginx (:8080)      │
              │  反向代理 + CORS     │
              └──────────┬───────────┘
                         │
                         ▼
            ┌───────────────────────┐
            │  Shop Service (:8001) │
            │   FastAPI 应用        │
            └───────┬───────────────┘
                    │
        ┌───────────┼───────────┐
        │           │           │
        ▼           ▼           ▼
   ┌─────────┐  ┌───────┐  ┌──────────┐
   │ PostgreSQL│  │ Redis │  │Scheduler │
   │  (:5432) │  │(:6379)│  │ (定时任务)│
   └─────────┘  └───────┘  └──────────┘
```

### 4.2 分层架构

项目采用 **清晰分层架构**，各层职责明确：

| 层级 | 目录 | 职责 |
|------|------|------|
| **API 层** | `apps/` | 处理 HTTP 请求、参数校验、响应格式化、路由注册 |
| **领域层** | `domain/` | 核心业务逻辑、状态机流转、领域模型 |
| **基础设施层** | `infrastructure/` | 数据库连接池、Redis 客户端、定时任务调度 |
| **公共层** | `common/` | 异常处理、日志、缓存服务、工具函数 |

### 4.3 数据流转

#### 4.3.1 请求处理流程

```
HTTP 请求
    ↓
Nginx 反向代理
    ↓
FastAPI 中间件（RequestID + CORS）
    ↓
路由匹配
    ↓
依赖注入（JWT 认证 / 内部 Token 认证）
    ↓
调用 Domain Service
    ↓
Database / Redis 操作
    ↓
返回响应（统一 JSON 格式）
```

#### 4.3.2 缓存策略（Cache-Aside）

```
读请求流程：
1. 先查 Redis
2. 命中 → 直接返回
3. 未命中 → 查 PostgreSQL → 回写 Redis → 返回

写请求流程：
1. 更新 PostgreSQL
2. 删除 Redis 对应 Key（下次读请求触发回写）
```

**缓存 Key 设计**：

| Key | 数据类型 | TTL | 说明 |
|-----|----------|-----|------|
| `hot:products:list` | JSON Array | 5 min | 热门商品列表 |
| `product:{id}` | JSON Object | 10 min | 单个商品详情 |
| `categories:tree` | JSON Array | 30 min | 分类树 |

---

## 五、模块详细说明

### 5.1 认证模块 (`apps/auth/`)

**功能**：用户注册、登录、登出、JWT 签发与验证

**认证流程**：
1. 用户登录 → 验证邮箱密码 → 签发 JWT Token
2. 后续请求携带 `Authorization: Bearer <token>`
3. 依赖注入 `get_current_user` 解析 Token 获取用户信息

**JWT Payload**：
```json
{
  "user_id": 1,
  "email": "user@example.com",
  "role": "user",
  "exp": 1234567890
}
```

### 5.2 商品模块 (`domain/products/`)

**功能**：商品 CRUD、上下架、热门商品、商品搜索

**关键特性**：
- 热门商品自动缓存（5分钟）
- 商品详情缓存（10分钟）
- 库存扣减使用数据库锁防超卖

**状态机**：
```
draft → on_sale ↔ off_sale
```

### 5.3 订单模块 (`domain/orders/`)

**功能**：创建订单、支付、取消、查询

**订单状态机**：
```
pending → paid → shipped → completed
  ↓
cancelled
```

**关键特性**：
- 创建订单时使用 `FOR UPDATE` 锁库存
- 超时订单自动取消（定时任务每5分钟扫描）
- 支付、取消等操作使用手动事务保证一致性

### 5.4 定时任务 (`infrastructure/scheduler.py`)

**任务**：超时订单自动取消

**配置**：
- 扫描间隔：5 分钟
- 超时阈值：30 分钟
- 处理方式：逐条订单独立事务

### 5.5 内部接口 (`apps/internal/`)

**用途**：供外部 AI 客服服务调用，只读查询

**认证方式**：`X-Internal-Token` Header

**接口清单**：
- `GET /internal/orders` - 查询用户订单
- `GET /internal/orders/{id}` - 订单详情
- `GET /internal/logistics` - 物流信息
- `GET /internal/after-sales` - 售后申请
- `GET /internal/products/search` - 商品搜索
- `GET /internal/products/{id}` - 商品详情
- `GET /internal/users/{id}` - 用户信息

---

## 六、数据库设计

### 6.1 核心表结构

| 表名 | 说明 |
|------|------|
| `shop.users` | 用户表 |
| `shop.categories` | 分类表（二级分类） |
| `shop.products` | 商品表 |
| `shop.cart_items` | 购物车项表 |
| `shop.orders` | 订单表 |
| `shop.order_items` | 订单项表 |
| `shop.payments` | 支付记录表 |
| `shop.logistics_records` | 物流记录表 |
| `shop.after_sale_requests` | 售后申请表 |

### 6.2 连接池配置

- **最小连接数**：2
- **最大连接数**：10
- **类型**：`ThreadedConnectionPool`

---

## 七、开发指南

### 7.1 本地开发（不使用 Docker）

```bash
# 1. 创建虚拟环境
python -m venv venv
venv\Scripts\activate

# 2. 安装依赖
cd shop-service
pip install -r requirements.txt

# 3. 配置环境变量（复制 .env 并修改）
# 确保 PostgreSQL 和 Redis 本地运行

# 4. 启动服务
uvicorn main:app --reload --port 8001
```

### 7.2 常用命令

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f shop-service

# 重启服务
docker-compose restart shop-service

# 停止服务
docker-compose down

# 停止并删除数据卷
docker-compose down -v

# 重新构建镜像
docker-compose up -d --build
```

### 7.3 API 文档

服务启动后访问：
- **Swagger UI**：http://localhost:8001/docs
- **ReDoc**：http://localhost:8001/redoc

---

## 八、环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DATABASE_URL` | PostgreSQL 连接字符串 | `postgresql://user:1234@postgres:5432/agent` |
| `REDIS_URL` | Redis 连接字符串 | `redis://redis:6379/0` |
| `JWT_SECRET` | JWT 签名密钥 | `your-jwt-secret-change-in-production` |
| `JWT_EXPIRATION_HOURS` | JWT 有效期（小时） | `24` |
| `INTERNAL_API_TOKEN` | 内部接口 Token | `your-internal-token-change-in-production` |
| `SHOP_SERVICE_PORT` | 服务端口 | `8001` |
| `LOG_LEVEL` | 日志级别 | `INFO` |

---

## 九、相关文档

- [需求设计文档](./docs/需求设计文档_v2.md)
- [技术设计方案](./docs/技术设计方案_v2.md)
- [API 文档](./docs/shop_serviceAPI文档.md)
- [开发实操指南](./docs/SDD开发实操指南.md)

---

## 十、许可证

本项目仅供学习和演示使用。
