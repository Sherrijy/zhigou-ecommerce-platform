#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试购物车和订单功能
"""
import sys
import json
import requests
import time

# 设置输出编码
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8080"


def test_register_and_login():
    """注册并登录测试用户"""
    print("\n" + "=" * 70)
    print("1. 用户注册")
    print("=" * 70)
    
    # 使用一个测试邮箱
    email = f"test_user_{int(time.time())}@example.com"
    password = "123456"
    nickname = "测试用户"
    
    register_data = {
        "email": email,
        "password": password,
        "nickname": nickname
    }
    
    register_resp = requests.post(
        f"{BASE_URL}/api/shop/auth/register",
        json=register_data
    )
    
    if register_resp.status_code == 200:
        print(f"✅ 注册成功！用户: {email}")
        token = register_resp.json()['data']['token']
        return token
    else:
        print(f"注册失败: {register_resp.text}")
        # 如果已注册，尝试登录
        login_data = {"email": email, "password": password}
        login_resp = requests.post(
            f"{BASE_URL}/api/shop/auth/login",
            json=login_data
        )
        if login_resp.status_code == 200:
            print(f"✅ 登录成功！")
            return login_resp.json()['data']['token']
        else:
            print(f"❌ 登录也失败: {login_resp.text}")
            sys.exit(1)


def test_get_products():
    """获取商品列表，找一个有图片的商品"""
    print("\n" + "=" * 70)
    print("2. 获取商品列表")
    print("=" * 70)
    
    resp = requests.get(f"{BASE_URL}/api/shop/products")
    
    if resp.status_code == 200:
        data = resp.json()['data']
        products = data['products']
        hot_products = data['hot_products']
        
        print(f"✅ 获取商品成功，共 {len(products)} 个商品")
        print(f"✅ 热门商品: {len(hot_products)} 个")
        
        # 找第一个有图片的商品
        for p in products + hot_products:
            if p.get('image_url'):
                print(f"找到有图片的商品: {p['name']} (ID: {p['id']})")
                print(f"图片链接: {p['image_url']}")
                return p['id']
        
        print("⚠️  没有找到有图片的商品，使用第一个商品")
        return products[0]['id'] if products else None
    else:
        print(f"❌ 获取商品失败: {resp.text}")
        return None


def test_add_to_cart(token, product_id):
    """添加商品到购物车"""
    print("\n" + "=" * 70)
    print("3. 添加商品到购物车")
    print("=" * 70)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    cart_data = {
        "product_id": product_id,
        "quantity": 1
    }
    
    resp = requests.post(
        f"{BASE_URL}/api/shop/cart",
        json=cart_data,
        headers=headers
    )
    
    if resp.status_code == 200:
        result = resp.json()
        print("✅ 添加到购物车成功！")
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return result['data']
    else:
        print(f"❌ 添加失败: {resp.text}")
        return None


def test_get_cart(token):
    """获取购物车，检查图片"""
    print("\n" + "=" * 70)
    print("4. 获取购物车（检查图片）")
    print("=" * 70)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    resp = requests.get(
        f"{BASE_URL}/api/shop/cart",
        headers=headers
    )
    
    if resp.status_code == 200:
        result = resp.json()
        print("✅ 获取购物车成功！")
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        cart_items = result.get('data', [])
        if cart_items:
            for item in cart_items:
                product = item.get('product', {})
                image_url = product.get('image_url')
                if image_url:
                    print(f"✅ 商品 {product.get('name')} 有图片: {image_url}")
                else:
                    print(f"❌ 商品 {product.get('name')} 没有图片")
        return cart_items
    else:
        print(f"❌ 获取购物车失败: {resp.text}")
        return []


def test_create_order(token):
    """创建订单"""
    print("\n" + "=" * 70)
    print("5. 创建订单")
    print("=" * 70)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    order_data = {
        "address": "测试地址",
        "phone": "13800138000"
    }
    
    resp = requests.post(
        f"{BASE_URL}/api/shop/orders",
        json=order_data,
        headers=headers
    )
    
    if resp.status_code == 200:
        result = resp.json()
        print("✅ 创建订单成功！")
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return result['data']
    else:
        print(f"❌ 创建订单失败: {resp.text}")
        return None


def test_cancel_order(token, order_id):
    """取消订单"""
    print("\n" + "=" * 70)
    print("6. 取消订单")
    print("=" * 70)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    resp = requests.post(
        f"{BASE_URL}/api/shop/orders/{order_id}/cancel",
        headers=headers
    )
    
    if resp.status_code == 200:
        result = resp.json()
        print("✅ 取消订单成功！")
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return True
    else:
        print(f"❌ 取消订单失败: {resp.text}")
        return False


def main():
    # 先检查服务状态
    try:
        health_resp = requests.get(f"{BASE_URL}/health", timeout=5)
        if health_resp.status_code == 200:
            print("✅ 服务运行正常！")
        else:
            print("⚠️  服务响应异常")
    except Exception as e:
        print(f"❌ 无法连接到服务: {e}")
        print("💡 请先运行: docker-compose up -d")
        sys.exit(1)
    
    # 1. 注册登录
    token = test_register_and_login()
    
    # 2. 获取商品
    product_id = test_get_products()
    if not product_id:
        print("❌ 没有可用商品")
        return
    
    # 3. 添加到购物车
    test_add_to_cart(token, product_id)
    
    # 4. 获取购物车（检查图片）
    cart_items = test_get_cart(token)
    
    # 5. 创建订单
    order = test_create_order(token)
    if order:
        order_id = order['id']
        
        # 6. 取消订单
        test_cancel_order(token, order_id)


if __name__ == "__main__":
    main()
