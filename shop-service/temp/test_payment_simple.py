#!/usr/bin/env python3
import requests
import json
import sys

# 设置输出编码
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8080"

def test_simple():
    """简单测试流程"""
    print("=== 开始测试支付流程 ===\n")
    
    # 1. 登录
    print("1. 登录...")
    url = f"{BASE_URL}/api/shop/auth/login"
    data = {
        "email": "user@example.com",
        "password": "admin123"
    }
    response = requests.post(url, json=data)
    print(f"   状态码: {response.status_code}")
    if response.status_code != 200:
        print(f"   失败: {response.text}")
        return
    result = response.json()
    token = result.get('data', {}).get('token')
    print(f"   [OK] 登录成功")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 2. 先清空购物车
    print("\n2. 清空购物车...")
    response = requests.get(f"{BASE_URL}/api/shop/cart", headers=headers)
    if response.status_code == 200:
        cart = response.json().get('data', [])
        for item in cart:
            product_id = item.get('product_id')
            requests.delete(f"{BASE_URL}/api/shop/cart/{product_id}", headers=headers)
        print(f"   [OK] 已清空购物车 ({len(cart)} 个商品)")
    
    # 3. 添加商品到购物车
    print("\n3. 添加商品到购物车...")
    data = {"product_id": 1, "quantity": 1}
    response = requests.post(f"{BASE_URL}/api/shop/cart", json=data, headers=headers)
    print(f"   状态码: {response.status_code}")
    if response.status_code != 200:
        print(f"   失败: {response.text}")
        return
    print(f"   [OK] 添加成功")
    
    # 4. 创建订单
    print("\n4. 创建订单...")
    data = {
        "address": "北京市朝阳区xxx街道",
        "phone": "13800138000"
    }
    response = requests.post(f"{BASE_URL}/api/shop/orders", json=data, headers=headers)
    print(f"   状态码: {response.status_code}")
    if response.status_code != 200:
        print(f"   失败: {response.text}")
        return
    result = response.json()
    order_id = result.get('data', {}).get('id')
    print(f"   [OK] 创建订单成功，订单ID: {order_id}")
    
    # 5. 支付订单 - 这是重点测试的
    print(f"\n5. 支付订单 (ID: {order_id})...")
    params = {"payment_method": "alipay"}
    response = requests.post(f"{BASE_URL}/api/shop/orders/{order_id}/pay", params=params, headers=headers)
    print(f"   状态码: {response.status_code}")
    if response.status_code != 200:
        print(f"   失败: {response.text}")
        return
    result = response.json()
    print(f"   响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    payment = result.get('data', {}).get('payment')
    order = result.get('data', {}).get('order')
    if payment and order:
        print(f"   [OK] 支付成功!")
        print(f"   - 订单状态: {order.get('status')}")
        print(f"   - 支付状态: {payment.get('status')}")
        print(f"   - 支付方式: {payment.get('payment_method')}")
    else:
        print(f"   [FAIL] 支付返回数据不完整")
        return
    
    # 6. 获取物流信息
    print(f"\n6. 获取物流信息...")
    response = requests.get(f"{BASE_URL}/api/shop/orders/{order_id}/logistics", headers=headers)
    print(f"   状态码: {response.status_code}")
    if response.status_code != 200:
        print(f"   失败: {response.text}")
        return
    result = response.json()
    print(f"   响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    logistics = result.get('data')
    if logistics:
        print(f"   [OK] 物流信息获取成功!")
        print(f"   - 运单号: {logistics.get('tracking_number')}")
        print(f"   - 快递公司: {logistics.get('carrier')}")
        print(f"   - 当前状态: {logistics.get('current_status')}")
        print(f"   - 当前位置: {logistics.get('current_location')}")
        timeline = logistics.get('timeline', [])
        print(f"   - 时间线: {len(timeline)} 条记录")
        for item in timeline:
            print(f"     * {item.get('created_at')} - {item.get('status_text')} - {item.get('location')}")
    
    print("\n=== 测试完成! ===")

if __name__ == "__main__":
    test_simple()
