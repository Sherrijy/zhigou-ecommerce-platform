import urllib.request
import urllib.parse
import json
import random
import string
import sys

sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = "http://localhost:8080/api/shop"

def random_email():
    return f"test_{''.join(random.choices(string.ascii_lowercase, k=8))}@example.com"

def random_password():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=12))

def make_request(method, url, data=None, headers=None):
    if headers is None:
        headers = {}
    
    if data is not None:
        data = json.dumps(data).encode('utf-8')
        headers['Content-Type'] = 'application/json'
    
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    
    try:
        with urllib.request.urlopen(req) as response:
            content = response.read().decode('utf-8')
            return response.status, json.loads(content) if content else {}
    except urllib.error.HTTPError as e:
        content = e.read().decode('utf-8')
        return e.code, json.loads(content) if content else {}
    except Exception as e:
        return None, str(e)

def test_order_full_flow():
    headers = {}
    user_data = {
        "email": random_email(),
        "password": random_password(),
        "nickname": "Test User"
    }
    
    print("\n=== 1. 用户注册 ===")
    status, data = make_request("POST", f"{BASE_URL}/auth/register", user_data)
    assert status == 200, f"注册失败: {status} - {data}"
    assert data["code"] == 0
    token = data["data"]["token"]
    headers["Authorization"] = f"Bearer {token}"
    print("[OK] 注册成功")
    
    print("\n=== 2. 用户登录 ===")
    login_data = {"email": user_data["email"], "password": user_data["password"]}
    status, data = make_request("POST", f"{BASE_URL}/auth/login", login_data)
    assert status == 200, f"登录失败: {status} - {data}"
    assert data["code"] == 0
    token = data["data"]["token"]
    headers["Authorization"] = f"Bearer {token}"
    print("[OK] 登录成功")
    
    print("\n=== 3. 获取用户信息 ===")
    status, data = make_request("GET", f"{BASE_URL}/auth/me", headers=headers)
    assert status == 200, f"获取用户信息失败: {status} - {data}"
    assert data["code"] == 0
    assert data["data"]["user"]["email"] == user_data["email"]
    print("[OK] 获取用户信息成功")
    
    print("\n=== 4. 获取商品列表 ===")
    status, data = make_request("GET", f"{BASE_URL}/products", headers=headers)
    assert status == 200, f"获取商品失败: {status} - {data}"
    assert data["code"] == 0
    assert len(data["data"]["products"]) > 0
    product = data["data"]["products"][0]
    print(f"[OK] 获取商品成功，选择商品: {product['name']}")
    
    print("\n=== 5. 添加商品到购物车 ===")
    cart_data = {"product_id": product["id"], "quantity": 2}
    status, data = make_request("POST", f"{BASE_URL}/cart", cart_data, headers)
    assert status == 200, f"添加购物车失败: {status} - {data}"
    assert data["code"] == 0
    print("[OK] 添加购物车成功")
    
    print("\n=== 6. 查看购物车 ===")
    status, data = make_request("GET", f"{BASE_URL}/cart", headers=headers)
    assert status == 200, f"获取购物车失败: {status} - {data}"
    assert data["code"] == 0
    assert len(data["data"]) > 0
    print(f"[OK] 获取购物车成功，共 {len(data['data'])} 件商品")
    
    print("\n=== 7. 创建订单 ===")
    order_data = {"address": "123 Test Street, Beijing", "phone": "13800138000"}
    status, data = make_request("POST", f"{BASE_URL}/orders", order_data, headers)
    assert status == 200, f"创建订单失败: {status} - {data}"
    assert data["code"] == 0
    order_id = data["data"]["id"]
    assert data["data"]["status"] == "pending"
    print(f"[OK] 创建订单成功，订单ID: {order_id}")
    
    print("\n=== 8. 查询订单详情 ===")
    status, data = make_request("GET", f"{BASE_URL}/orders/{order_id}", headers=headers)
    assert status == 200, f"查询订单失败: {status} - {data}"
    assert data["code"] == 0
    assert data["data"]["id"] == order_id
    print("[OK] 查询订单详情成功")
    
    print("\n=== 9. 查询订单列表 ===")
    status, data = make_request("GET", f"{BASE_URL}/orders", headers=headers)
    assert status == 200, f"查询订单列表失败: {status} - {data}"
    assert data["code"] == 0
    assert len(data["data"]["orders"]) >= 1
    print(f"[OK] 查询订单列表成功，共 {len(data['data']['orders'])} 个订单")
    
    print("\n=== 10. 订单创建后购物车为空 ===")
    status, data = make_request("GET", f"{BASE_URL}/cart", headers=headers)
    assert status == 200, f"获取购物车失败: {status} - {data}"
    assert data["code"] == 0
    assert len(data["data"]) == 0
    print("[OK] 购物车已清空")
    
    print("\n=== 订单完整流程测试通过 ===")

def test_order_edge_cases():
    print("\n=== 测试空购物车创建订单 ===")
    headers = {}
    user_data = {"email": random_email(), "password": random_password(), "nickname": "Empty Cart User"}
    
    status, data = make_request("POST", f"{BASE_URL}/auth/register", user_data)
    token = data["data"]["token"]
    headers["Authorization"] = f"Bearer {token}"
    
    status, data = make_request("POST", f"{BASE_URL}/orders", {"address": "123 Street", "phone": "13800138000"}, headers)
    assert data["code"] == 42201, f"预期错误码42201，实际: {data['code']}"
    print("[OK] 空购物车创建订单返回正确错误码")

if __name__ == "__main__":
    test_order_full_flow()
    test_order_edge_cases()