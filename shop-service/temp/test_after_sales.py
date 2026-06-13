#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试用户售后提交功能
"""
import sys
import json
import requests

# 设置 Windows 控制台编码为 UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8080/api/shop"

def main():
    print("="*60)
    print("测试用户售后提交功能")
    print("="*60)
    
    # 1. 用户登录
    print("\n1. 登录获取 token...")
    login_data = {
        "email": "user@example.com",
        "password": "admin123"
    }
    login_resp = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"   状态码: {login_resp.status_code}")
    
    if login_resp.status_code != 200:
        print(f"   ❌ 登录失败: {login_resp.text}")
        return
    
    login_result = login_resp.json()
    access_token = login_result["data"]["token"]
    print(f"   ✅ 登录成功!")
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # 2. 创建一个已支付的订单用于测试售后
    print("\n2. 创建已支付订单...")
    
    # 先清空购物车
    cart_resp = requests.get(f"{BASE_URL}/cart", headers=headers)
    if cart_resp.status_code == 200:
        cart = cart_resp.json().get("data", [])
        for item in cart:
            product_id = item.get("product_id")
            requests.delete(f"{BASE_URL}/cart/{product_id}", headers=headers)
    
    # 添加商品到购物车
    add_cart_resp = requests.post(f"{BASE_URL}/cart", json={"product_id": 1, "quantity": 1}, headers=headers)
    print(f"   添加商品到购物车: {'成功' if add_cart_resp.status_code == 200 else '失败'}")
    
    # 创建订单
    create_order_data = {
        "address": "北京市朝阳区xxx街道",
        "phone": "13800138000"
    }
    create_order_resp = requests.post(f"{BASE_URL}/orders", json=create_order_data, headers=headers)
    print(f"   创建订单: {'成功' if create_order_resp.status_code == 200 else '失败'}")
    
    if create_order_resp.status_code != 200:
        print(f"   ❌ 创建订单失败: {create_order_resp.text}")
        return
    
    order_data = create_order_resp.json().get("data", {})
    order_id = order_data["id"]
    
    # 支付订单
    pay_params = {"payment_method": "alipay"}
    pay_resp = requests.post(f"{BASE_URL}/orders/{order_id}/pay", params=pay_params, headers=headers)
    print(f"   支付订单: {'成功' if pay_resp.status_code == 200 else '失败'}")
    
    if pay_resp.status_code != 200:
        print(f"   ❌ 支付订单失败: {pay_resp.text}")
        return
    
    pay_result = pay_resp.json()
    paid_order = pay_result.get('data', {}).get('order')
    
    order_id = paid_order["id"]
    print(f"   ✅ 找到已支付订单, ID: {order_id}, 金额: {paid_order['total_amount']}")
    
    # 3. 提交售后申请 (仅退款)
    print("\n3. 提交售后申请 (仅退款)...")
    after_sale_data = {
        "order_id": order_id,
        "type": "refund",
        "reason": "商品与描述不符，申请退款"
    }
    after_sale_resp = requests.post(f"{BASE_URL}/after-sales", json=after_sale_data, headers=headers)
    print(f"   状态码: {after_sale_resp.status_code}")
    
    if after_sale_resp.status_code != 200:
        print(f"   ❌ 提交售后失败: {after_sale_resp.text}")
        return
    
    after_sale_result = after_sale_resp.json()
    after_sale = after_sale_result["data"]
    print(f"   ✅ 售后申请提交成功!")
    print(f"      - 售后ID: {after_sale['id']}")
    print(f"      - 订单ID: {after_sale['order_id']}")
    print(f"      - 售后类型: {after_sale['type_text']}")
    print(f"      - 当前状态: {after_sale['status_text']}")
    print(f"      - 原因: {after_sale['reason']}")
    
    # 4. 查询售后申请列表
    print("\n4. 查询售后申请列表...")
    list_resp = requests.get(f"{BASE_URL}/after-sales", headers=headers)
    print(f"   状态码: {list_resp.status_code}")
    
    if list_resp.status_code == 200:
        list_result = list_resp.json()
        after_sales_list = list_result.get("data", [])
        print(f"   ✅ 找到 {len(after_sales_list)} 条售后记录")
        for idx, req in enumerate(after_sales_list, 1):
            print(f"      {idx}. ID: {req['id']}, 类型: {req['type_text']}, 状态: {req['status_text']}")
    
    print("\n" + "="*60)
    print("✅ 售后功能测试完成!")
    print("="*60)

if __name__ == "__main__":
    main()
