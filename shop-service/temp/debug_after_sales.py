#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试售后提交接口 - 解决 "请输入订单编号" 问题
"""
import sys
import json
import requests

# 设置输出编码
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8080/api/shop"

print("=" * 70)
print("售后接口调试工具")
print("=" * 70)

# 1. 先登录获取 token
print("\n1. 登录获取 token...")
login_data = {"email": "user@example.com", "password": "admin123"}
login_resp = requests.post(f"{BASE_URL}/auth/login", json=login_data)
print(f"   登录状态码: {login_resp.status_code}")
if login_resp.status_code != 200:
    print(f"   ❌ 登录失败: {login_resp.text}")
    sys.exit(1)

token = login_resp.json()["data"]["token"]
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}
print(f"   ✅ Token 获取成功")

# 2. 创建订单并支付
print("\n2. 创建一个测试订单...")

# 清空购物车
cart_resp = requests.get(f"{BASE_URL}/cart", headers=headers)
if cart_resp.status_code == 200:
    cart = cart_resp.json().get("data", [])
    for item in cart:
        product_id = item.get("product_id")
        requests.delete(f"{BASE_URL}/cart/{product_id}", headers=headers)

# 添加商品
add_cart_data = {"product_id": 1, "quantity": 1}
requests.post(f"{BASE_URL}/cart", json=add_cart_data, headers=headers)

# 创建订单
order_data = {"address": "测试地址", "phone": "13800001111"}
order_resp = requests.post(f"{BASE_URL}/orders", json=order_data, headers=headers)
order_id = order_resp.json()["data"]["id"]
print(f"   已创建订单，订单ID: {order_id}")

# 支付订单
pay_params = {"payment_method": "alipay"}
pay_resp = requests.post(f"{BASE_URL}/orders/{order_id}/pay", params=pay_params, headers=headers)
print(f"   订单已支付: {pay_resp.status_code == 200}")

print("\n" + "=" * 70)
print("现在测试不同的请求方式！")
print("=" * 70)

# 测试 1: 正确的 JSON 请求
print("\n【测试 1】正确的 JSON 请求 (order_id, type, reason)...")
correct_data = {
    "order_id": order_id,
    "type": "refund",
    "reason": "测试退款"
}
resp1 = requests.post(f"{BASE_URL}/after-sales", json=correct_data, headers=headers)
print(f"   状态码: {resp1.status_code}")
print(f"   响应: {json.dumps(resp1.json(), indent=2, ensure_ascii=False)}")
if resp1.status_code == 200:
    print("   ✅ 成功！")

# 测试 2: 用 order_no 代替 order_id
print("\n【测试 2】错误的参数名 (用 order_no)...")
wrong_param_data = {
    "order_no": order_id,
    "type": "refund",
    "reason": "测试"
}
resp2 = requests.post(f"{BASE_URL}/after-sales", json=wrong_param_data, headers=headers)
print(f"   状态码: {resp2.status_code}")
print(f"   响应: {json.dumps(resp2.json(), indent=2, ensure_ascii=False)}")

# 测试 3: 表单提交 (x-www-form-urlencoded)
print("\n【测试 3】表单提交 (application/x-www-form-urlencoded)...")
form_headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/x-www-form-urlencoded"
}
form_data = f"order_id={order_id}&type=refund&reason=测试"
resp3 = requests.post(f"{BASE_URL}/after-sales", data=form_data, headers=form_headers)
print(f"   状态码: {resp3.status_code}")
print(f"   响应: {json.dumps(resp3.json(), indent=2, ensure_ascii=False)}")

print("\n" + "=" * 70)
print("✅ 调试完成！")
print("=" * 70)
print("\n📋 正确的请求格式应该是：")
print("URL: POST http://localhost:8080/api/shop/after-sales")
print("Headers:")
print("  Content-Type: application/json")
print("  Authorization: Bearer <your-token>")
print("Body (JSON):")
print(json.dumps({"order_id": 1, "type": "refund", "reason": "原因"}, indent=2, ensure_ascii=False))
print("\n❌ 常见错误：")
print("- 参数名错误：order_id 写成 order_no / orderId")
print("- Content-Type 错误：没设置为 application/json")
print("- 请求体格式不对：用了表单提交而非 JSON")
