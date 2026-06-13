#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接访问8001端口测试
"""
import requests
import json

BASE_URL = "http://localhost:8001/api/shop"

print("直接测试后端8001端口...\n")

# 1. 测试商品列表
print("测试商品列表：")
r = requests.get(f"{BASE_URL}/products", timeout=5)
print(f"状态码: {r.status_code}")

if r.status_code == 200:
    data = r.json()
    products = data['data']['products']
    hot_products = data['data']['hot_products']
    
    print(f"\n找到 {len(products)} 个商品")
    
    if products:
        first_product = products[0]
        print(f"\n第一个商品:")
        print(f"  名称: {first_product['name']}")
        print(f"  图片URL: {first_product['image_url']}")
        
        if first_product['image_url']:
            print("  ✅ 图片存在！")
        else:
            print("  ❌ 图片缺失！")

print("\n" + "="*60)

# 2. 测试商品详情
print("\n测试商品详情（ID=1）：")
r = requests.get(f"{BASE_URL}/products/1", timeout=5)
print(f"状态码: {r.status_code}")

if r.status_code == 200:
    product = r.json()['data']
    print(f"\n商品详情:")
    print(f"  ID: {product['id']}")
    print(f"  名称: {product['name']}")
    print(f"  图片URL: {product['image_url']}")
    
    if product['image_url']:
        print("  ✅ 商品详情页有图片了！")
    else:
        print("  ❌ 图片缺失！")
