import requests
import json

BASE_URL = "http://localhost:8080"

def test_login(email, password, name):
    print(f"\n{'='*60}")
    print(f"测试 {name} 登录...")
    print(f"{'='*60}")
    
    url = f"{BASE_URL}/api/shop/auth/login"
    data = {"email": email, "password": password}
    
    try:
        response = requests.post(url, json=data, headers={"Content-Type": "application/json"})
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            if result["code"] == 0:
                print(f"✅ {name} 登录成功！")
                user = result["data"]["user"]
                print(f"   用户ID: {user['id']}")
                print(f"   邮箱: {user['email']}")
                print(f"   昵称: {user['nickname']}")
                print(f"   角色: {user['role']}")
                return True
            else:
                print(f"❌ {name} 登录失败: {result['message']}")
        else:
            print(f"❌ 请求失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 发生错误: {str(e)}")
    
    return False

if __name__ == "__main__":
    print("="*60)
    print("开始测试电商系统登录功能")
    print("="*60)
    
    # 测试普通用户
    user_ok = test_login("user@example.com", "admin123", "普通用户")
    
    # 测试管理员
    admin_ok = test_login("admin@example.com", "admin123", "管理员")
    
    print(f"\n{'='*60}")
    print("测试总结:")
    print(f"{'='*60}")
    print(f"普通用户: {'✅ 成功' if user_ok else '❌ 失败'}")
    print(f"管理员: {'✅ 成功' if admin_ok else '❌ 失败'}")
    print(f"{'='*60}")
