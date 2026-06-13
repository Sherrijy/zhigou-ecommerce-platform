#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试8080端口（通过Nginx）
"""
import requests
import sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8080/api/shop"

print("测试通过8080端口（Nginx）访问...\n")

# 测试商品列表（无需认证）
print("1. 测试商品列表...")
r = requests.get(f"{BASE_URL}/products", timeout=10)
print(f"状态码: {r.status_code}")

if r.status_code == 200:
    data = r.json()
    products = data['data']['products']
    print(f"✅ 成功！找到 {len(products)} 个商品")
    if products:
        print(f"   第一个商品: {products[0]['name']}")
        print(f"   图片URL: {products[0]['image_url']}")

print("\n2. 测试登录...")
login_data = {
    "email": "user@example.com",
    "password": "admin123"
}

r = requests.post(f"{BASE_URL}/auth/login", json=login_data, timeout=10)
print(f"状态码: {r.status_code}")

if r.status_code == 200:
    print("✅ 登录成功！")
else:
    print(f"❌ 登录失败: {r.text}")
