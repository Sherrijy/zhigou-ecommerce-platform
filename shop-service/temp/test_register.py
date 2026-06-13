import requests
import json

BASE_URL = "http://localhost:8080"

print("="*60)
print("先注册一个新用户...")
print("="*60)

url = f"{BASE_URL}/api/shop/auth/register"
data = {"email": "test@example.com", "password": "123456", "nickname": "测试用户"}

try:
    response = requests.post(url, json=data, headers={"Content-Type": "application/json"})
    print(f"注册状态码: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"注册响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result["code"] == 0:
            token = result["data"]["token"]
            print(f"\nOK: 注册成功！现在用新账号登录...")
            print("="*60)
            
            # 尝试登录
            login_url = f"{BASE_URL}/api/shop/auth/login"
            login_response = requests.post(login_url, json={"email": "test@example.com", "password": "123456"})
            print(f"登录状态码: {login_response.status_code}")
            
            if login_response.status_code == 200:
                login_result = login_response.json()
                print(f"登录响应: {json.dumps(login_result, indent=2, ensure_ascii=False)}")
                
                if login_result["code"] == 0:
                    print("\nOK: 登录成功！")
                    print(f"用户: {login_result['data']['user']['nickname']}")
                    print(f"角色: {login_result['data']['user']['role']}")
                else:
                    print(f"FAIL: 登录失败: {login_result['message']}")
            else:
                print(f"FAIL: 登录请求失败: {login_response.text}")
        else:
            print(f"FAIL: 注册失败: {result['message']}")
    else:
        print(f"FAIL: 注册请求失败: {response.text}")
        
except Exception as e:
    print(f"FAIL: 发生错误: {str(e)}")
