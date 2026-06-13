# ============================================
# Shop Service Dockerfile
# ============================================
# 该Dockerfile用于构建电商平台后端服务的Docker镜像
# 基于Python 3.10-slim镜像，包含最小化的运行环境

# 使用官方Python 3.10-slim作为基础镜像
# slim版本只包含核心Python运行时，体积更小，安全性更高
FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 复制依赖清单文件
# 先复制requirements.txt可以利用Docker的层缓存机制
# 只有当requirements.txt改变时才会重新安装依赖
COPY requirements.txt .

# 安装Python依赖
# --no-cache-dir: 不使用缓存，减小镜像体积
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
# 这一步应该放在依赖安装之后，以充分利用缓存
COPY . .

# 暴露服务端口
# 8001是FastAPI服务默认监听的端口
EXPOSE 8001

# 启动命令
# 使用uvicorn作为ASGI服务器运行FastAPI应用
# --host 0.0.0.0: 允许外部访问
# --port 8001: 监听8001端口
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
