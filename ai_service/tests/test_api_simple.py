import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

# 测试 1: 导入检查
print("=" * 60)
print("测试 1: 导入检查")
print("=" * 60)

try:
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    print("✓ FastAPI 导入成功")
except Exception as e:
    print(f"✗ FastAPI 导入失败: {e}")
    sys.exit(1)

try:
    from main import app
    print("✓ main 模块导入成功")
except Exception as e:
    print(f"✗ main 模块导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 创建测试客户端
client = TestClient(app)

# 测试 2: 健康检查接口
print("\n" + "=" * 60)
print("测试 2: 健康检查接口")
print("=" * 60)

try:
    response = client.get("/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    if response.status_code == 200 and response.json().get("status") == "healthy":
        print("✓ 健康检查通过")
    else:
        print("✗ 健康检查失败")
except Exception as e:
    print(f"✗ 健康检查异常: {e}")
    import traceback
    traceback.print_exc()

# 测试 3: 生成测试 Token 并测试认证接口
print("\n" + "=" * 60)
print("测试 3: 认证和会话接口")
print("=" * 60)

try:
    import jwt
    JWT_SECRET = os.getenv("JWT_SECRET", "your-jwt-secret-change-in-production")
    
    # 生成测试 Token
    token = jwt.encode({"user_id": 1, "email": "test@example.com"}, JWT_SECRET, algorithm="HS256")
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✓ 测试 Token 生成成功")
    
    # 测试创建会话
    print("\n测试创建会话...")
    response = client.post("/api/ai/conversations", headers=headers)
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        conv_data = response.json()
        conv_id = conv_data["conversation_id"]
        print(f"✓ 会话创建成功: {conv_id}")
        
        # 测试列出会话
        print("\n测试列出会话...")
        response = client.get("/api/ai/conversations", headers=headers)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print(f"✓ 会话列表获取成功，共 {len(response.json())} 个会话")
        
        # 测试获取单个会话
        print("\n测试获取单个会话...")
        response = client.get(f"/api/ai/conversations/{conv_id}", headers=headers)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print(f"✓ 会话详情获取成功")
        
        # 测试获取消息
        print("\n测试获取会话消息...")
        response = client.get(f"/api/ai/conversations/{conv_id}/messages", headers=headers)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print(f"✓ 会话消息获取成功")
        
        # 测试删除会话
        print("\n测试删除会话...")
        response = client.delete(f"/api/ai/conversations/{conv_id}", headers=headers)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print(f"✓ 会话删除成功")
    else:
        print(f"✗ 会话创建失败: {response.text}")
except Exception as e:
    print(f"✗ 认证和会话测试异常: {e}")
    import traceback
    traceback.print_exc()

# 测试总结
print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
