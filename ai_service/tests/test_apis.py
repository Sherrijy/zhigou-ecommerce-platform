import os
import sys
import jwt
import requests
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET", "your-jwt-secret-change-in-production")
API_BASE_URL = "http://localhost:8002"

def generate_test_token(user_id: int = 1):
    """生成测试用的 JWT token"""
    payload = {
        "user_id": user_id,
        "email": f"test{user_id}@example.com",
        "role": "user"
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return token

def test_health_check():
    """测试健康检查接口"""
    print("\n=== 测试健康检查接口 ===")
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        if response.status_code == 200 and response.json().get("status") == "healthy":
            print("✅ 健康检查通过")
            return True
        else:
            print("❌ 健康检查失败")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False

def test_create_conversation(token: str):
    """测试创建会话接口"""
    print("\n=== 测试创建会话接口 ===")
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.post(f"{API_BASE_URL}/api/ai/conversations", headers=headers, timeout=10)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            conv = response.json()
            print(f"响应: {conv}")
            print("✅ 创建会话成功")
            return conv["conversation_id"]
        else:
            print(f"响应: {response.text}")
            print("❌ 创建会话失败")
            return None
    except Exception as e:
        print(f"❌ 创建会话异常: {e}")
        return None

def test_list_conversations(token: str):
    """测试列出会话接口"""
    print("\n=== 测试列出会话接口 ===")
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_BASE_URL}/api/ai/conversations", headers=headers, timeout=10)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            convs = response.json()
            print(f"响应: {convs}")
            print("✅ 列出会话成功")
            return convs
        else:
            print(f"响应: {response.text}")
            print("❌ 列出会话失败")
            return None
    except Exception as e:
        print(f"❌ 列出会话异常: {e}")
        return None

def test_get_conversation(token: str, conversation_id: str):
    """测试获取单个会话接口"""
    print("\n=== 测试获取单个会话接口 ===")
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_BASE_URL}/api/ai/conversations/{conversation_id}", headers=headers, timeout=10)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            conv = response.json()
            print(f"响应: {conv}")
            print("✅ 获取会话成功")
            return conv
        else:
            print(f"响应: {response.text}")
            print("❌ 获取会话失败")
            return None
    except Exception as e:
        print(f"❌ 获取会话异常: {e}")
        return None

def test_get_messages(token: str, conversation_id: str):
    """测试获取会话消息接口"""
    print("\n=== 测试获取会话消息接口 ===")
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_BASE_URL}/api/ai/conversations/{conversation_id}/messages", headers=headers, timeout=10)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            messages = response.json()
            print(f"响应: {messages}")
            print("✅ 获取消息成功")
            return messages
        else:
            print(f"响应: {response.text}")
            print("❌ 获取消息失败")
            return None
    except Exception as e:
        print(f"❌ 获取消息异常: {e}")
        return None

def test_chat(token: str, conversation_id: str = None):
    """测试聊天接口"""
    print("\n=== 测试聊天接口 ===")
    headers = {"Authorization": f"Bearer {token}"}
    body = {
        "message": "你好，请介绍一下自己",
        "conversation_id": conversation_id
    }
    try:
        response = requests.post(f"{API_BASE_URL}/api/ai/chat", headers=headers, json=body, timeout=60)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"响应: {result}")
            print("✅ 聊天成功")
            return result
        else:
            print(f"响应: {response.text}")
            print("❌ 聊天失败")
            return None
    except Exception as e:
        print(f"❌ 聊天异常: {e}")
        return None

def test_delete_conversation(token: str, conversation_id: str):
    """测试删除会话接口"""
    print("\n=== 测试删除会话接口 ===")
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.delete(f"{API_BASE_URL}/api/ai/conversations/{conversation_id}", headers=headers, timeout=10)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"响应: {result}")
            print("✅ 删除会话成功")
            return True
        else:
            print(f"响应: {response.text}")
            print("❌ 删除会话失败")
            return False
    except Exception as e:
        print(f"❌ 删除会话异常: {e}")
        return False

def main():
    print("=" * 50)
    print("开始测试 AI 服务接口")
    print("=" * 50)

    # 生成测试 token
    token = generate_test_token(1)
    print(f"\n测试 Token: {token[:30]}...")

    results = []

    # 1. 健康检查
    results.append(("健康检查", test_health_check()))

    # 等待服务稳定
    print("\n等待服务稳定...")
    time.sleep(2)

    # 2. 创建会话
    conv_id = test_create_conversation(token)
    results.append(("创建会话", conv_id is not None))

    if conv_id:
        # 3. 列出会话
        results.append(("列出会话", test_list_conversations(token) is not None))
        
        # 4. 获取单个会话
        results.append(("获取会话", test_get_conversation(token, conv_id) is not None))
        
        # 5. 获取消息
        results.append(("获取消息", test_get_messages(token, conv_id) is not None))
        
        # 6. 聊天
        chat_result = test_chat(token, conv_id)
        results.append(("聊天", chat_result is not None))
        
        # 7. 删除会话
        results.append(("删除会话", test_delete_conversation(token, conv_id)))

    # 汇总结果
    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)
    for test_name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{test_name}: {status}")

    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    print(f"\n总计: {passed_count}/{total_count} 通过")

if __name__ == "__main__":
    main()
