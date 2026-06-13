import os
import sys
from pathlib import Path

# 确保从当前文件启动时，可以正常导入项目内的本地包。
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 在读取配置前加载本地 .env 文件中的环境变量。
load_dotenv()

from infrastructure.database import init_database
from utils import ConversationManager
from domain.customer_service.graph import MultiAgentGraph
from apps import customer_service_router
from apps.customer_service import set_instances

app = FastAPI(
    title="AI 智能客服服务",
    version="2.0.0",
    description="LangGraph 多智能体客服，对接 shop-service",
)

# 允许浏览器客户端和其他服务跨域调用该 API。
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 客服路由共享的运行时实例。
conversation_manager = ConversationManager(
    max_context_turns=int(os.getenv("CONVERSATION_MAX_CONTEXT_TURNS", "5"))
)
agent_graph = MultiAgentGraph(conversation_manager)
set_instances(conversation_manager, agent_graph)

# 注册客服相关接口。
app.include_router(customer_service_router)


@app.on_event("startup")
def startup():
    # 应用启动时初始化数据库资源。
    init_database()


@app.get("/health")
async def health_check():
    # 轻量级健康检查接口，供部署平台或容器编排系统探测服务状态。
    return {"status": "healthy", "service": "ai-service"}


if __name__ == "__main__":
    import uvicorn

    # 本地开发入口；Docker 启动时会使用 Dockerfile 中的 CMD。
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8002"))
    uvicorn.run(app, host=host, port=port, reload=False)
