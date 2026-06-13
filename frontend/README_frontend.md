# Trae Commerce Frontend

这是一个基于 Vite、React、TypeScript 的电商前端项目，包含普通用户商城端、管理员后台和智能客服抽屉。前端通过统一 API 网关访问 `shop-service` 和 `ai-service` 两类后端服务。

## 快速开始

### 1. 准备环境

建议使用 Node.js 20 或更高版本。项目已经包含 `package-lock.json`，推荐使用 npm 安装依赖。

```bash
npm install
```

### 2. 配置接口地址

复制环境变量示例文件：

```bash
cp .env.example .env
```

Windows PowerShell 可以使用：

```powershell
Copy-Item .env.example .env
```

`.env.example` 当前内容如下：

```env
VITE_API_BASE=http://localhost:8080
VITE_AI_API_BASE=http://localhost:8002
```

`VITE_API_BASE` 是 shop 业务接口入口。`VITE_AI_API_BASE` 是 AI 客服接口入口。

如果 nginx 或 API 网关已经代理了 `/api/ai/*`，两者可以都配置成 `http://localhost:8080`。当前本地环境中，`http://localhost:8080/api/ai/*` 返回 404，而 `http://localhost:8002/api/ai/*` 可访问，所以本地联调建议让 AI 直接指向 `8002`。

开发环境常见转发关系如下：

```text
/api/shop/* -> shop-service
/api/ai/*   -> ai-service
```

### 3. 启动开发服务

```bash
npm run dev
```

Vite 默认监听端口为 `5173`，并且配置了 `--host 0.0.0.0`，本机访问地址通常是：

```text
http://localhost:5173
```

项目使用 `HashRouter`，页面路由会带 `#`，例如：

```text
http://localhost:5173/#/
http://localhost:5173/#/login
http://localhost:5173/#/admin/products
```

### 4. 构建生产包

```bash
npm run build
```

该命令会先执行 TypeScript 类型检查，再通过 Vite 输出静态资源到 `dist/`。

### 5. 本地预览生产包

```bash
npm run preview
```

## 常用账号

登录页内置了两个体验入口，是否可用取决于后端是否已经初始化这些用户：

| 角色 | 邮箱 | 密码 | 登录后入口 |
| --- | --- | --- | --- |
| 普通用户 | `user@example.com` | `123456` | 商城首页 |
| 管理员 | `admin@example.com` | `123456` | 商品管理 |

如果后端没有预置用户，可以先通过注册入口创建普通用户。管理员账号通常需要后端侧提前创建或修改角色。

## 技术栈

| 技术 | 用途 |
| --- | --- |
| React 19 | 构建页面组件、状态和交互 |
| React DOM 19 | 将 React 应用挂载到浏览器 DOM |
| React Router DOM 7 | 管理前端路由、布局嵌套和登录跳转 |
| TypeScript 5.7 | 提供静态类型、接口模型和编译检查 |
| Vite 6 | 开发服务、热更新、生产构建 |
| @vitejs/plugin-react | React 的 Vite 插件 |
| lucide-react | 页面导航、按钮和状态图标 |
| 原生 fetch | 调用后端 HTTP API 和 SSE 流式接口 |
| CSS | 全局样式、布局、响应式页面和组件外观 |

## 项目目录说明

```text
.
├── docs/
├── src/
│   ├── api/
│   ├── auth/
│   ├── components/
│   │   ├── ai/
│   │   └── layouts/
│   ├── pages/
│   │   ├── admin/
│   │   └── store/
│   ├── utils/
│   ├── App.tsx
│   ├── main.tsx
│   ├── styles.css
│   ├── types.ts
│   └── vite-env.d.ts
├── .env.example
├── index.html
├── package.json
├── package-lock.json
├── tsconfig.json
├── tsconfig.node.json
└── vite.config.ts
```

### 根目录

| 路径 | 作用 |
| --- | --- |
| `.env.example` | 环境变量示例，定义 `VITE_API_BASE` 和 `VITE_AI_API_BASE` |
| `index.html` | Vite HTML 入口，提供 React 挂载节点 |
| `package.json` | 项目依赖和脚本配置 |
| `package-lock.json` | npm 依赖锁定文件 |
| `tsconfig.json` | 前端 TypeScript 编译配置 |
| `tsconfig.node.json` | Vite 配置文件相关的 TypeScript 配置 |
| `vite.config.ts` | Vite 配置，包含 React 插件、相对路径构建和开发端口 |
| `dist/` | 生产构建产物目录，执行 `npm run build` 后生成 |
| `node_modules/` | npm 安装后的依赖目录 |
| `docs/` | 项目需求、技术方案和后端接口说明 |

### `docs/`

| 文件 | 内容 |
| --- | --- |
| `综合需求大纲.md` | 项目综合需求说明 |
| `需求设计文档_v2.md` | 更细的业务需求设计 |
| `技术设计方案_v2.md` | 技术方案和实现规划 |
| `shop_serviceAPI文档.md` | 电商业务接口文档 |
| `frontend-api-integration.md` | 前端对接 shop 和 AI 服务的整合说明 |
| `AI服务对接开发指南.md` | AI 服务与 shop-service 的协作方式 |

### `src/`

| 路径 | 作用 |
| --- | --- |
| `main.tsx` | React 应用启动入口，挂载 `HashRouter` 和 `App` |
| `App.tsx` | 全局 Provider、路由表、商城端和管理端路由层次 |
| `styles.css` | 全局样式，覆盖页面布局、表单、卡片、导航、弹窗、客服抽屉等 |
| `types.ts` | 后端数据模型类型定义，例如用户、商品、订单、售后、会话消息 |
| `vite-env.d.ts` | Vite 类型声明 |

### `src/api/`

| 文件 | 作用 |
| --- | --- |
| `client.ts` | API 基础封装，读取接口基础地址、拼接 URL、注入 token、处理响应和错误 |
| `shop.ts` | 电商业务接口封装，包括登录、商品、分类、购物车、订单、售后、管理端接口 |
| `ai.ts` | AI 会话接口封装，包括会话列表、消息列表、删除会话和 SSE 流式聊天 |

### `src/auth/`

| 文件 | 作用 |
| --- | --- |
| `AuthContext.tsx` | 登录态上下文，负责保存用户和 token、刷新当前用户、登录、注册、退出 |

登录成功后，前端会将数据保存到浏览器本地：

```text
localStorage.token -> JWT token
localStorage.user  -> 当前用户信息
```

页面刷新时，`AuthProvider` 会调用 `/api/shop/auth/me` 校验 token 是否仍然有效。校验失败时会清除本地登录态。

### `src/components/`

| 路径 | 作用 |
| --- | --- |
| `ProtectedRoute.tsx` | 路由守卫，限制未登录用户和角色不匹配用户访问页面 |
| `Feedback.tsx` | 通用反馈组件，包括 Toast、Confirm、Loading、Error、Empty、StatusBadge |
| `layouts/StoreLayout.tsx` | 商城端布局，包含顶部导航、用户操作区和智能客服入口 |
| `layouts/AdminLayout.tsx` | 管理端布局，包含侧边栏导航和管理员信息区 |
| `ai/AiAssistant.tsx` | 智能客服抽屉，处理会话列表、消息加载、流式回复和删除会话 |

### `src/pages/`

| 路径 | 作用 |
| --- | --- |
| `AuthPage.tsx` | 登录和注册页，支持用户和管理员快捷登录入口 |
| `store/StoreHomePage.tsx` | 商城首页，加载分类、商品列表、热门商品、搜索和分页 |
| `store/ProductDetailPage.tsx` | 商品详情页，支持选择数量并加入购物车 |
| `store/CartPage.tsx` | 购物车页，支持修改数量、删除商品和进入结算 |
| `store/CheckoutPage.tsx` | 结算页，填写地址和电话后创建订单 |
| `store/OrdersPage.tsx` | 我的订单页，支持筛选、支付、取消、查看物流和跳转售后 |
| `store/AfterSalesPage.tsx` | 售后页，提交退款、退货、换货申请并查看申请记录 |
| `admin/AdminProductsPage.tsx` | 管理端商品页，支持创建、编辑、上下架商品 |
| `admin/AdminCategoriesPage.tsx` | 管理端分类页，支持创建、编辑、删除一级和二级分类 |
| `admin/AdminOrdersPage.tsx` | 管理端订单页，按状态查看店铺订单 |

### `src/utils/`

| 文件 | 作用 |
| --- | --- |
| `format.ts` | 金额、时间、状态文本、商品占位图等展示格式化工具 |

## 路由层次

项目使用 `HashRouter`，路由定义集中在 `src/App.tsx`。

| 路由 | 页面 | 权限 |
| --- | --- | --- |
| `/login` | 登录/注册 | 公开 |
| `/` | 商城首页 | 公开 |
| `/products/:id` | 商品详情 | 公开 |
| `/cart` | 购物车 | 普通用户 |
| `/checkout` | 结算 | 普通用户 |
| `/orders` | 我的订单 | 普通用户 |
| `/after-sales` | 售后服务 | 普通用户 |
| `/admin/products` | 商品管理 | 管理员 |
| `/admin/categories` | 分类管理 | 管理员 |
| `/admin/orders` | 订单查看 | 管理员 |
| `*` | 兜底跳转首页 | 公开 |

路由守卫由 `ProtectedRoute` 完成：

1. 登录态还在校验时显示加载状态。
2. 未登录访问受保护页面时跳转到 `/login`。
3. 已登录但角色不匹配时，管理员跳到 `/admin/products`，普通用户跳到 `/`。

## 逻辑框架

整体逻辑可以理解为五层：

```text
浏览器入口
  -> main.tsx
  -> App.tsx 全局 Provider 和路由
  -> Layout 布局层
  -> Page 页面层
  -> api 服务层
  -> 后端服务
```

### 1. 入口层

`main.tsx` 将 React 应用挂载到 `index.html` 的 `root` 节点，并用 `HashRouter` 包裹应用。

### 2. 全局上下文层

`App.tsx` 注入三个全局上下文：

| Provider | 作用 |
| --- | --- |
| `AuthProvider` | 管理登录态、用户信息、角色和退出 |
| `ToastProvider` | 提供全局轻提示 |
| `ConfirmProvider` | 提供全局确认弹窗 |

### 3. 路由和布局层

商城端页面都挂在 `StoreLayout` 下。这个布局提供顶部导航、登录按钮、用户信息、购物车和订单入口，并在普通用户登录后显示 `AiAssistant`。

管理端页面都挂在 `AdminLayout` 下。这个布局提供左侧导航，用于切换商品、分类和订单管理页面。

### 4. 页面业务层

页面组件负责：

1. 维护局部状态，例如表单、列表、加载中、错误信息。
2. 在 `useEffect` 中加载初始数据。
3. 调用 `src/api` 中的接口函数。
4. 根据接口结果更新 UI。
5. 通过 `useToast` 和 `useConfirm` 给出操作反馈。

### 5. API 服务层

所有后端请求都集中在 `src/api`：

```text
页面组件
  -> src/api/shop.ts 或 src/api/ai.ts
  -> src/api/client.ts
  -> fetch
  -> VITE_API_BASE / VITE_AI_API_BASE
```

这样页面不需要关心 token、基础地址、统一响应包和错误处理细节。

## 与后端如何交互

### 基础地址

前端所有请求都基于：

```ts
import.meta.env.VITE_API_BASE || "http://localhost:8080"
```

AI 请求优先基于：

```ts
import.meta.env.VITE_AI_API_BASE || import.meta.env.VITE_API_BASE
```

生产或联调环境只需要修改 `.env`：

```env
VITE_API_BASE=https://your-api-domain.example.com
VITE_AI_API_BASE=https://your-api-domain.example.com
```

### 认证方式

登录或注册成功后，`shop-service` 返回用户信息和 token：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "user": {
      "id": 1,
      "email": "user@example.com",
      "role": "user"
    },
    "token": "jwt-token"
  }
}
```

前端保存 token 后，后续请求会自动追加：

```http
Authorization: Bearer <token>
```

实现位置：

```text
src/api/client.ts -> authHeaders()
```

### 统一响应格式

电商接口通过 `apiRequest<T>()` 处理统一响应包：

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

处理规则：

1. HTTP 状态码不是 2xx 时抛出 `ApiError`。
2. 响应体存在 `code` 且不等于 `0` 时抛出 `ApiError`。
3. 成功时只返回 `data`，页面拿到的是业务数据本身。

### Shop 接口

`src/api/shop.ts` 封装了商城和管理端接口。

| 功能 | 方法 |
| --- | --- |
| 登录 | `POST /api/shop/auth/login` |
| 注册 | `POST /api/shop/auth/register` |
| 当前用户 | `GET /api/shop/auth/me` |
| 退出登录 | `POST /api/shop/auth/logout` |
| 分类列表 | `GET /api/shop/categories` |
| 商品列表 | `GET /api/shop/products` |
| 商品详情 | `GET /api/shop/products/:id` |
| 购物车列表 | `GET /api/shop/cart` |
| 加入购物车 | `POST /api/shop/cart` |
| 修改购物车数量 | `PUT /api/shop/cart/:product_id` |
| 删除购物车商品 | `DELETE /api/shop/cart/:product_id` |
| 创建订单 | `POST /api/shop/orders` |
| 我的订单 | `GET /api/shop/orders` |
| 支付订单 | `POST /api/shop/orders/:id/pay` |
| 取消订单 | `POST /api/shop/orders/:id/cancel` |
| 查看物流 | `GET /api/shop/orders/:id/logistics` |
| 创建售后 | `POST /api/shop/after-sales` |
| 售后列表 | `GET /api/shop/after-sales` |
| 管理端分类 | `/api/shop/admin/categories` |
| 管理端商品 | `/api/shop/admin/products` |
| 管理端订单 | `/api/shop/admin/orders` |

### AI 接口

`src/api/ai.ts` 封装智能客服接口。AI 服务复用同一个 JWT token，不需要前端额外传 `user_id`。

| 功能 | 接口 |
| --- | --- |
| 会话列表 | `GET /api/ai/conversations` |
| 创建会话 | `POST /api/ai/conversations` |
| 会话消息 | `GET /api/ai/conversations/:conversation_id/messages` |
| 删除会话 | `DELETE /api/ai/conversations/:conversation_id` |
| 流式聊天 | `POST /api/ai/chat/stream` |

流式聊天使用 `fetch` 读取 `ReadableStream`，而不是 `EventSource`。原因是该接口需要 `POST body` 和 `Authorization` 请求头。

请求示例：

```json
{
  "conversation_id": "uuid，可选",
  "message": "我的订单到哪里了？"
}
```

SSE 事件类型：

| 事件 | 前端处理 |
| --- | --- |
| `stage` | 更新当前处理阶段，例如识别意图、查询订单、生成回复 |
| `token` | 将文本片段追加到当前 AI 消息气泡 |
| `done` | 结束流式状态，保存会话 ID，刷新会话列表 |
| `error` | 展示错误提示并结束加载状态 |

### 网关或 nginx 建议

如果使用 nginx 做统一入口，建议配置类似：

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

AI 流式接口必须关闭缓冲，否则前端可能无法实时收到 `token` 事件。

## 主要业务流程

### 普通用户购物流程

```mermaid
flowchart TD
  A["访问商城首页"] --> B["加载分类和商品"]
  B --> C["搜索或筛选商品"]
  C --> D["查看商品详情"]
  D --> E["加入购物车"]
  E --> F["进入购物车"]
  F --> G["提交结算信息"]
  G --> H["创建订单"]
  H --> I["支付、取消、查看物流"]
  I --> J["需要时提交售后"]
```

### 管理员维护流程

```mermaid
flowchart TD
  A["管理员登录"] --> B["进入管理后台"]
  B --> C["维护商品分类"]
  B --> D["创建或编辑商品"]
  D --> E["商品上架或下架"]
  B --> F["查看店铺订单"]
```

### 智能客服流程

```mermaid
flowchart TD
  A["用户打开智能客服"] --> B["加载会话列表"]
  B --> C["选择或新建会话"]
  C --> D["发送问题"]
  D --> E["POST /api/ai/chat/stream"]
  E --> F["接收 stage 事件"]
  E --> G["接收 token 事件并追加文本"]
  E --> H["接收 done 事件"]
  H --> I["刷新会话列表和消息"]
```

## 分层关系

```text
src/main.tsx
  挂载 React 和 HashRouter

src/App.tsx
  注入 AuthProvider、ToastProvider、ConfirmProvider
  定义商城端和管理端路由

src/components/layouts/
  StoreLayout 管理商城导航和智能客服入口
  AdminLayout 管理后台侧边栏和管理页面出口

src/pages/
  页面组件处理具体业务和表单交互

src/api/
  client.ts 负责通用请求能力
  shop.ts 负责电商 API
  ai.ts 负责 AI API 和 SSE

src/types.ts
  定义前后端共享的数据结构
```

## 开发约定

1. 新增后端接口时，优先在 `src/types.ts` 补充数据类型。
2. 再在 `src/api/shop.ts` 或 `src/api/ai.ts` 中封装请求函数。
3. 页面只调用 API 封装函数，不直接拼接 `fetch` 请求。
4. 需要登录或角色限制的页面，通过 `ProtectedRoute` 包裹。
5. 通用提示、确认框、空状态、错误提示优先复用 `Feedback.tsx`。
6. 新增页面时，在 `App.tsx` 增加路由，并确认应该挂在 `StoreLayout` 还是 `AdminLayout` 下。
7. 中文源码、文档和配置建议统一保存为 UTF-8，避免终端或编辑器中出现乱码。

## 构建和部署说明

`vite.config.ts` 中设置了：

```ts
base: "./"
```

这表示构建后的静态资源使用相对路径，适合部署到非域名根路径或直接由静态服务器托管。

部署时通常只需要：

1. 设置正确的 `.env` 或构建环境变量 `VITE_API_BASE`、`VITE_AI_API_BASE`。
2. 执行 `npm run build`。
3. 将 `dist/` 目录交给 nginx、静态资源服务器或前端托管平台。
4. 确保后端网关支持 `/api/shop/*` 和 `/api/ai/*`。
5. 确保 AI SSE 接口关闭代理缓冲。

## 相关文档

更细的业务和接口说明可以查看：

```text
docs/frontend-api-integration.md
docs/shop_serviceAPI文档.md
docs/AI服务对接开发指南.md
docs/技术设计方案_v2.md
docs/需求设计文档_v2.md
docs/综合需求大纲.md
```
