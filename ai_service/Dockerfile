FROM python:3.11-slim

# 设置容器内的工作目录。
WORKDIR /app

# 先安装依赖，代码变更时 Docker 可以复用这一层缓存。
COPY requirements.txt .
RUN python -m pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# 将服务源码复制到镜像中。
COPY . .

# FastAPI 服务在容器内监听 8002 端口。
EXPOSE 8002

# 使用 Uvicorn 启动 API，并绑定到所有网卡以便容器外访问。
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"]
