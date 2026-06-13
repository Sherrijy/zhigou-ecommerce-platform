#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试商品详情页面的图片是否正常显示
"""
import sys
import requests
import json

# 设置输出编码
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8080/api/shop"

print("=" * 70)
print("测试商品详情接口图片是否正常")
print("=" * 70)

# 1. 登录获取 token
login_data = {"email": "user@example.com", "password": "admin123"}
login_resp = requests.post(f"{BASE_URL}/auth/login", json=login_data)
token = login_resp.json()['data']['token']
headers = {"Authorization": f"Bearer {token}"}

# 2. 测试获取商品详情（商品ID=1，肯定有图片）
print("\n测试商品ID=1的详情：")
detail_resp = requests.get(f"{BASE_URL}/products/1", headers=headers)
print(f"状态码：{detail_resp.status_code}")

if detail_resp.status_code == 200:
    product_data = detail_resp.json()['data']
    print(f"\n商品信息：")
    print(f"  ID: {product_data['id']}")
    print(f"  名称: {product_data['name']}")
    print(f"  图片URL: {product_data['image_url']}")
    
    if product_data['image_url']:
        print("\n✅ 成功！商品详情页面现在有图片了！")
    else:
        print("\n❌ 失败！图片URL为空")

# 3. 测试热门商品列表，看看图片是否正常
print("\n" + "=" * 70)
print("测试热门商品列表：")
hot_resp = requests.get(f"{BASE_URL}/products/hot", headers=headers)
print(f"状态码：{hot_resp.status_code}")

if hot_resp.status_code == 200:
    hot_products = hot_resp.json()['data']
    print(f"\n热门商品数量：{len(hot_products)}")
    for p in hot_products[:3]:
        print(f"  - {p['name']}: {p.get('image_url')}")

print("\n" + "=" * 70)
print("测试完成！")
