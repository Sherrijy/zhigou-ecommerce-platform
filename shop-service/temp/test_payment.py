#!/usr/bin/env python3
import requests
import json
import sys

# 设置输出编码
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8080"

def test_login():
    """测试登录接口"""
    print("=== 1. 登录测试 ===")
    url = f"{BASE_URL}/api/shop/auth/login"
    data = {
        "email": "user@example.com",
        "password": "admin123"
    }
    
    response = requests.post(url, json=data)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        token = result.get('data', {}).get('token')
        if token:
            print("[OK] 登录成功")
            return token
    print("[FAIL] 登录失败")
    return None

def test_add_to_cart(token):
    """测试添加到购物车"""
    print("\n=== 2. 添加商品到购物车 ===")
    url = f"{BASE_URL}/api/shop/cart"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    data = {
        "product_id": 1,
        "quantity": 1
    }
    
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        print("[OK] 添加购物车成功")
    else:
        print("[FAIL] 添加购物车失败")
    
    return response.status_code == 200

def test_get_cart(token):
    """测试获取购物车"""
    print("\n=== 3. 获取购物车 ===")
    url = f"{BASE_URL}/api/shop/cart"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(url, headers=headers)
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    cart_items = result.get('data', [])
    if cart_items:
        print(f"[OK] 获取购物车成功，共有 {len(cart_items)} 个商品")
    return cart_items

def test_create_order(token):
    """测试创建订单"""
    print("\n=== 4. 创建订单 ===")
    url = f"{BASE_URL}/api/shop/orders"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    data = {
        "address": "北京市朝阳区xxx街道",
        "phone": "13800138000"
    }
    
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        order = result.get('data')
        order_id = order.get('id')
        print(f"[OK] 创建订单成功，订单ID: {order_id}")
        return order_id
    print("[FAIL] 创建订单失败")
    return None

def test_pay_order(token, order_id):
    """测试支付订单"""
    print(f"\n=== 5. 支付订单 (ID: {order_id}) ===")
    url = f"{BASE_URL}/api/shop/orders/{order_id}/pay"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    params = {
        "payment_method": "alipay"
    }
    
    response = requests.post(url, params=params, headers=headers)
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        payment = result.get('data', {}).get('payment')
        order = result.get('data', {}).get('order')
        if payment and order:
            print("[OK] 支付成功")
            print(f"   - 订单状态: {order.get('status')}")
            print(f"   - 支付状态: {payment.get('status')}")
            print(f"   - 支付方式: {payment.get('payment_method')}")
            return True
    print("[FAIL] 支付失败")
    return False

def test_get_logistics(token, order_id):
    """测试获取物流信息"""
    print(f"\n=== 6. 获取物流信息 (订单ID: {order_id}) ===")
    url = f"{BASE_URL}/api/shop/orders/{order_id}/logistics"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(url, headers=headers)
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        logistics = result.get('data')
        if logistics:
            print("[OK] 获取物流信息成功")
            print(f"   - 运单号: {logistics.get('tracking_number')}")
            print(f"   - 快递公司: {logistics.get('carrier')}")
            print(f"   - 当前状态: {logistics.get('current_status')} ({logistics.get('current_status_text')})")
            print(f"   - 当前位置: {logistics.get('current_location')}")
            timeline = logistics.get('timeline', [])
            print(f"   - 物流时间线: {len(timeline)} 条记录")
            return True
    print("[FAIL] 获取物流信息失败")
    return False

def main():
    print("开始测试支付流程...\n")
    
    # 1. 登录
    token = test_login()
    if not token:
        print("\n测试中止：登录失败")
        return
    
    # 2. 添加到购物车
    if not test_add_to_cart(token):
        print("\n测试中止：添加购物车失败")
        return
    
    # 3. 获取购物车
    test_get_cart(token)
    
    # 4. 创建订单
    order_id = test_create_order(token)
    if not order_id:
        print("\n测试中止：创建订单失败")
        return
    
    # 5. 支付订单
    if not test_pay_order(token, order_id):
        print("\n测试中止：支付失败")
        return
    
    # 6. 获取物流信息
    test_get_logistics(token, order_id)
    
    print("\n所有测试完成！")

if __name__ == "__main__":
    main()
