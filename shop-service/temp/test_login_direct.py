#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接测试8001端口的登录接口
"""
import requests
import sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8001/api/shop"

print("直接测试8001端口的登录接口...\n")

login_data = {
    "email": "user@example.com",
    "password": "admin123"
}

print("发送登录请求...")
r = requests.post(f"{BASE_URL}/auth/login", json=login_data, timeout=10)

print(f"状态码: {r.status_code}")
print(f"响应头: {dict(r.headers)}")
print(f"响应内容: {r.text[:500]}")

if r.status_code == 200:
    print("\n✅ 登录成功！")
    data = r.json()
    print(f"Token: {data['data']['token'][:20]}...")
else:
    print("\n❌ 登录失败")
