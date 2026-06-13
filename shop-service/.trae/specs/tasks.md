# 电商平台 - 任务分解与实现计划

## [x] Task 1：项目初始化与基础架构
- **Priority**：P0
- **Depends On**：None
- **Description**：
  - 创建项目目录结构（shop-service/ 主应用目录）
  - 创建 requirements.txt 依赖文件
  - 创建 .env 模板文件
  - 创建项目入口 main.py
  - 配置 FastAPI 应用框架
- **Acceptance Criteria Addressed**：所有 AC（基础设施）
- **Test Requirements**：
  - `programmatic`：FastAPI 应用能正常启动，访问根路径返回健康检查响应
  - `human-judgement`：目录结构符合技术设计方案
- **Notes**：参考技术设计方案中的项目结构

## [x] Task 2：基础设施层（数据库 + Redis + 连接池）
- **Priority**：P0
- **Depends On**：Task 1
- **Description**：
  - 实现数据库连接池（psycopg2 ThreadedConnectionPool）
  - 实现 Redis 客户端连接
  - 实现数据库迁移脚本（init.sql）
  - 创建 infrastructure/ 目录结构
- **Acceptance Criteria Addressed**：NFR-2
- **Test Requirements**：
  - `programmatic`：能正常连接 PostgreSQL 和 Redis
  - `programmatic`：连接池配置符合要求

## [x] Task 3：日志与中间件
- **Priority**：P0
- **Depends On**：Task 1
- **Description**：
  - 实现 RequestIDMiddleware
  - 实现 RequestLogMiddleware
  - 实现全局异常处理器
  - 配置 CORS 中间件
- **Acceptance Criteria Addressed**：NFR-3
- **Test Requirements**：
  - `programmatic`：请求包含 Request ID，日志中包含 Request ID
  - `programmatic`：异常返回统一 JSON 格式响应

## [x] Task 4：认证与鉴权
- **Priority**：P0
- **Depends On**：Task 2, Task 3
- **Description**：
  - 实现用户注册接口
  - 实现用户登录接口（JWT 签发）
  - 实现 JWT 验证依赖
  - 实现内部接口 Token 验证
- **Acceptance Criteria Addressed**：AC-C1, AC-I1
- **Test Requirements**：
  - `programmatic`：注册/登录接口正常工作
  - `programmatic`：JWT Token 正确验证

## [x] Task 5：分类与商品模块（C 端读接口）
- **Priority**：P0
- **Depends On**：Task 4
- **Description**：
  - 实现商品列表接口（分类筛选、关键词搜索）
  - 实现商品详情接口
  - 实现分类树接口
- **Acceptance Criteria Addressed**：AC-C2
- **Test Requirements**：
  - `programmatic`：商品列表、详情、分类树接口正常返回

## [x] Task 6：购物车模块
- **Priority**：P0
- **Depends On**：Task 5
- **Description**：
  - 实现添加购物车接口（UPSERT）
  - 实现修改购物车数量接口
  - 实现删除购物车项接口
  - 实现查看购物车接口
- **Acceptance Criteria Addressed**：AC-C3
- **Test Requirements**：
  - `programmatic`：购物车操作正确，同一商品重复添加数量叠加

## [x] Task 7：订单模块（创建、支付、取消）
- **Priority**：P0
- **Depends On**：Task 6
- **Description**：
  - 实现创建订单接口（事务锁库存）
  - 实现模拟支付接口（幂等）
  - 实现手动取消订单接口
  - 实现订单列表、详情接口
- **Acceptance Criteria Addressed**：AC-C4, AC-C5
- **Test Requirements**：
  - `programmatic`：订单创建、支付、取消符合事务要求

## [x] Task 8：物流与售后模块
- **Priority**：P0
- **Depends On**：Task 7
- **Description**：
  - 实现查询物流接口
  - 实现申请售后接口
  - 实现查询售后进度接口
- **Acceptance Criteria Addressed**：AC-C4（物流/售后）
- **Test Requirements**：
  - `programmatic`：物流与售后接口正常工作

## [x] Task 9：B 端管理模块
- **Priority**：P0
- **Depends On**：Task 8
- **Description**：
  - 实现分类管理接口（增删改查）
  - 实现商品管理接口（CRUD、上下架）
  - 实现查看全部订单接口
- **Acceptance Criteria Addressed**：AC-B1
- **Test Requirements**：
  - `programmatic`：B 端接口正常工作，权限控制正确

## [x] Task 10：内部接口模块
- **Priority**：P0
- **Depends On**：Task 4
- **Description**：
  - 实现订单查询内部接口
  - 实现物流查询内部接口
  - 实现售后查询内部接口
  - 实现商品查询内部接口
  - 实现用户查询内部接口
- **Acceptance Criteria Addressed**：AC-I1
- **Test Requirements**：
  - `programmatic`：内部接口 Token 认证生效
  - `programmatic`：返回格式符合要求

## [x] Task 11：Redis 缓存集成
- **Priority**：P0
- **Depends On**：Task 5, Task 9
- **Description**：
  - 集成热门商品列表缓存
  - 集成商品详情缓存
  - 集成分类树缓存
  - 在 B 端操作时清除对应缓存
- **Acceptance Criteria Addressed**：AC-C2, NFR-1
- **Test Requirements**：
  - `programmatic`：缓存命中时返回数据，写操作清除缓存

## [x] Task 12：定时任务（超时订单取消）
- **Priority**：P0
- **Depends On**：Task 7
- **Description**：
  - 集成 APScheduler
  - 实现超时订单取消逻辑（逐条事务）
  - 在 FastAPI lifespan 中启动调度器
- **Acceptance Criteria Addressed**：AC-C5
- **Test Requirements**：
  - `programmatic`：定时任务能正常启动和关闭

## [x] Task 13：Docker 与部署配置
- **Priority**：P0
- **Depends On**：Task 12
- **Description**：
  - 创建 Dockerfile 用于 shop-service
  - 创建 docker-compose.yml
  - 创建 nginx 配置文件
  - 配置环境变量
- **Acceptance Criteria Addressed**：NFR-4
- **Test Requirements**：
  - `human-judgement`：docker compose up -d 能成功启动所有服务

## [x] Task 14：种子数据与演示数据
- **Priority**：P0
- **Depends On**：Task 13
- **Description**：
  - 准备初始化 SQL 种子数据（分类、商品、管理员账号）
  - 准备物流演示数据
  - 准备售后演示数据
- **Acceptance Criteria Addressed**：所有 C 端和 B 端功能演示
- **Test Requirements**：
  - `programmatic`：数据库初始化成功
