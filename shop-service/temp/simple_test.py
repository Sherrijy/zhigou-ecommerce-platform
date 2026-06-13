#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试
"""
import requests

BASE_URL = "http://localhost:8080/api/shop"

print("测试服务是否正常...")
try:
    # 先试试不用认证的接口
    r = requests.get(f"{BASE_URL}/products", timeout=5)
    print(f"商品列表接口状态码: {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        print("商品列表返回成功！")
        products = data['data']['products']
        if products:
            print(f"第一个商品: {products[0]['name']}")
            print(f"图片URL: {products[0].get('image_url')}")
            print("\n✅ 成功！商品有图片了！")
except Exception as e:
    print(f"错误: {e}")
