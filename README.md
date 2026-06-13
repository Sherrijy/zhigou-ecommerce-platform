# **智购云 · 全栈电商智能客服平台**

包含商城前端、AI 智能客服和电商后端的全栈项目。

## 项目组成

| 项目                            | 技术栈                            | 端口   | 说明                  |
| ----------------------------- | ------------------------------ | ---- | ------------------- |
| [shop-service](shop-service/) | FastAPI + PostgreSQL + Redis   | 8080 | 电商后端，商品/订单/售后/用户    |
| [ai\_service](ai_service/)    | FastAPI + LangGraph + pgvector | 8002 | AI 客服，意图识别/FAQ/多智能体 |
| [frontend](frontend/)         | React + TypeScript + Vite      | 5173 | 商城前端，H5 风格界面        |

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   浏览器     │ ──── │  前端 5173  │ ──── │ shop 8080   │
└─────────────┘      └─────────────┘      └─────────────┘
                           │                     │
                           │                     │
                           ▼                     │
                     ┌─────────────┐            │
                     │ ai 8002     │ ──────────┘
                     └─────────────┘   (内部调用)
```

## 运行条件

- Docker Desktopr软件已经下载
- 端口 8080、5432、6379、8002、5173 未被占用
- 拿到阿里云 DashScope API Key（用于对话和向量模型）
- 建议使用 Node.js 20 或更高版本。项目已经包含 `package-lock.json`，推荐使用 npm 安装依赖。

## 部署步骤

### 1. 准备并启动 shop-service

```powershell
cd shop-service       #或者再此目录下打开cmd也可以
copy .env.example .env   # 复制环境变量
```

<br />

env里，自己随机生成两串**不一样**32位**随机字符串填入**

```Python
#env
JWT_SECRET=your-jwt-secret
INTERNAL_API_TOKEN=your-internal-token
```

打开docker软件，再命令行执行：

```powershell
docker compose up -d     # 启动所有服务
```

<br />

确认 `shop-service_default` 网络存在：

```powershell
docker network ls
```

### 2. 配置并启动 ai-service

```powershell
cd ai_service
copy .env.example .env
```

编辑 `ai_service/.env`，填入以下配置：

| 配置项                  | 说明                                |
| -------------------- | --------------------------------- |
| `MODEL_API_KEY`      | 阿里云 DashScope API Key（用于对话模型）     |
| `EMBEDDING_API_KEY`  | 阿里云 DashScope API Key（用于向量模型）     |
| `JWT_SECRET`         | **必须与 shop-service/.env 中的值完全相同** |
| `INTERNAL_API_TOKEN` | **必须与 shop-service/.env 中的值完全相同** |

```powershell
docker compose up -d --build
```

启动后初始化 FAQ 向量库：

```powershell
docker compose exec ai-service python scripts/seed_faq.py
```

### 3. 配置并启动前端

```powershell
cd frontend
copy .env.example .env   # 或手动创建 .env
npm install
npm run dev
```

访问 <http://localhost:5173>

## 默认账号

| 角色   | 邮箱                                           | 密码       |
| ---- | -------------------------------------------- | -------- |
| 测试用户 | [user@example.com](mailto:admin@example.com) | admin123 |
| 管理员  | <admin@example.com>                          | admin123 |

## 目录结构

```
trae/
├── shop-service/          # 电商后端
│   ├── shop-service/      # 应用代码
│   │   ├── apps/          # API 路由层
│   │   │   ├── auth/      # 认证
│   │   │   ├── b_end/     # 管理端接口
│   │   │   ├── c_end/     # 用户端接口
│   │   │   └── internal/   # 内部接口(供AI服务调用)
│   │   ├── domain/        # 业务领域层
│   │   ├── common/        # 公共模块
│   │   └── infrastructure/# 基础设施层
│   ├── nginx/             # Nginx 配置
│   ├── docker-compose.yml  # 服务编排
│   └── init.sql           # 数据库初始化
│
├── ai_service/            # AI 客服后端
│   ├── apps/              # API 接口层
│   ├── domain/            # LangGraph 多智能体编排
│   ├── tools/             # 订单/物流/售后/FAQ 查询
│   ├── clients/           # shop-service 客户端
│   ├── llm/               # 大模型调用
│   ├── infrastructure/    # 数据库/向量库
│   ├── docker-compose.yml
│   └── requirements.txt
│
└── frontend/              # React 前端
    ├── src/
    │   ├── api/           # HTTP 请求封装
    │   ├── auth/          # 登录态管理
    │   ├── components/    # 通用组件
    │   │   ├── ai/        # AI 客服抽屉
    │   │   └── layouts/   # 布局组件
    │   └── pages/         # 页面
    │       ├── store/     # 商城页面
    │       └── admin/     # 管理页面
    ├── package.json
    └── vite.config.ts
```

## 重要提醒

### 分享给他人前

**必须删除以下文件**，它们包含敏感信息：

```
shop-service/.env
ai_service/.env
frontend/.env.local
```

让对方重新从 `.env.example` 复制并配置。

### 密钥同步

`ai_service/.env` 中的以下值必须与 `shop-service/.env` 保持一致：

```env
JWT_SECRET=your-jwt-secret
INTERNAL_API_TOKEN=your-internal-token
```

### 容器网络

ai-service 依赖 shop-service 创建的 Docker 网络。**必须先启动 shop-service**，ai-service 才能正常连接数据库和内部接口。

## 常用命令

```powershell
# shop-service
docker compose -f shop-service/docker-compose.yml up -d --build
docker compose -f shop-service/docker-compose.yml logs -f

# ai-service
docker compose -f ai_service/docker-compose.yml up -d --build
docker compose -f ai_service/docker-compose.yml logs -f
docker compose -f ai_service/docker-compose.yml exec ai-service python scripts/seed_faq.py

# 前端
cd frontend && npm run dev
```

## 服务地址

| 服务                   | 地址                             |
| -------------------- | ------------------------------ |
| 商城前端                 | <http://localhost:5173>        |
| API 入口               | <http://localhost:8080>        |
| shop-service Swagger | <http://localhost:8001/docs>   |
| ai-service 健康检查      | <http://localhost:8002/health> |
| ai-service Swagger   | <http://localhost:8002/docs>   |

