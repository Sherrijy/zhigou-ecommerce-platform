"""
Shop Service - 电商平台后端服务主入口

这是电商平台的核心服务入口文件，负责：
1. 初始化FastAPI应用实例
2. 配置生命周期管理（启动/关闭）
3. 注册中间件（CORS、请求ID追踪）
4. 注册路由（认证、C端、B端、内部接口）
5. 统一异常处理

技术栈：
- FastAPI 2.0+ - 高性能异步Web框架
- PostgreSQL - 关系型数据库
- Redis - 缓存与会话管理
- APScheduler - 定时任务调度
- JWT - 身份认证
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv
import uuid
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入内部模块
from common.logger import logger, set_request_id, get_request_id
from common.exceptions import ShopException
from infrastructure import (
    init_db_pool, close_db_pool,    # 数据库连接池管理
    init_redis, close_redis,        # Redis客户端管理
    init_scheduler, start_scheduler, shutdown_scheduler  # 定时任务调度
)
from apps.auth.routes import router as auth_router       # 认证路由
from apps.c_end import router as c_end_router           # C端（用户端）路由
from apps.b_end import router as b_end_router           # B端（管理端）路由
from apps.internal.routes import router as internal_router  # 内部接口路由

# 加载环境变量
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI生命周期管理器
    
    在应用启动时执行初始化操作，在应用关闭时执行清理操作。
    
    启动流程：
    1. 初始化数据库连接池
    2. 初始化Redis客户端
    3. 初始化定时任务调度器
    4. 启动定时任务
    
    关闭流程：
    1. 关闭定时任务调度器
    2. 关闭Redis连接
    3. 关闭数据库连接池
    """
    logger.info("Starting up Shop Service...")
    
    # 初始化基础设施
    init_db_pool()
    init_redis()
    init_scheduler()
    start_scheduler()
    
    logger.info("Shop Service started successfully")
    yield
    
    logger.info("Shutting down Shop Service...")
    shutdown_scheduler()
    close_redis()
    close_db_pool()
    logger.info("Shop Service shutdown complete")


# 创建FastAPI应用实例
app = FastAPI(
    title="Shop Service",
    description="电商平台服务 - 提供商品管理、订单处理、用户认证等核心功能",
    version="2.1.0",
    lifespan=lifespan  # 绑定生命周期管理器
)

# 配置CORS跨域中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],           # 允许所有来源（生产环境应限制具体域名）
    allow_credentials=True,        # 允许携带凭证
    allow_methods=["*"],           # 允许所有HTTP方法
    allow_headers=["*"],           # 允许所有请求头
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """
    请求ID中间件
    
    为每个请求生成唯一的请求ID，用于日志追踪和问题排查。
    请求ID会添加到请求头和响应头中（X-Request-ID）。
    """
    # 从请求头获取或生成新的请求ID
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())[:8]
    set_request_id(request_id)
    
    # 记录请求日志
    logger.info(f"Request: {request.method} {request.url.path}")
    
    # 处理请求
    response = await call_next(request)
    
    # 在响应头中返回请求ID
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(ShopException)
async def shop_exception_handler(request: Request, exc: ShopException):
    """
    自定义异常处理器
    
    捕获并处理所有ShopException异常，返回统一的错误响应格式。
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,           # 业务错误码
            "message": exc.message,     # 错误信息
            "request_id": get_request_id()  # 请求ID，用于追踪
        }
    )


@app.get("/")
async def root():
    """
    健康检查接口（根路径）
    
    返回服务运行状态，用于快速验证服务是否正常启动。
    """
    return {"message": "Shop Service is running", "status": "healthy"}


@app.get("/health")
async def health_check():
    """
    健康检查接口
    
    标准健康检查端点，用于容器编排和负载均衡器检测服务状态。
    """
    return {"status": "healthy", "service": "shop-service"}


# 注册路由
app.include_router(auth_router)       # 认证接口（注册、登录、登出）
app.include_router(c_end_router)      # C端接口（面向普通用户）
app.include_router(b_end_router)      # B端接口（面向管理员）
app.include_router(internal_router)   # 内部接口（面向系统内部调用）
