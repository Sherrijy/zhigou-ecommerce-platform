#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 B 端发布商品功能
"""
import sys
import json
import requests

# 设置输出编码
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8080"

print("=" * 70)
print("B 端发布商品功能测试")
print("=" * 70)

# 1. 用管理员账号登录
print("\n1. 管理员登录...")
login_data = {"email": "admin@example.com", "password": "admin123"}
login_resp = requests.post(
    f"{BASE_URL}/api/shop/auth/login", 
    json=login_data
)
print(f"   登录状态码: {login_resp.status_code}")
if login_resp.status_code != 200:
    print(f"   ❌ 登录失败: {login_resp.text}")
    sys.exit(1)

token = login_resp.json()["data"]["token"]
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}
print(f"   ✅ 管理员登录成功！")

print("\n" + "=" * 70)
print("📸 图片链接写法示例（推荐）")
print("=" * 70)
print("\n1. 使用在线占位图片服务（测试开发用）：")
print("   - https://loremflickr.com/400/400/iphone,smartphone")
print("   - https://picsum.photos/400/400?random=1")
print("   - https://placehold.co/400x400")
print("\n2. 使用真实的在线图片链接：")
print("   - 你可以用任何公开可访问的图片 URL")
print("\n3. 稍后我会展示如何上传本地图片到项目（如果需要）")

# 准备商品数据，图片链接就用和 demo 里类似的
print("\n" + "=" * 70)
print("2. 创建新商品...")
product_data = {
    "name": "测试智能手表",
    "description": "这是一个测试商品，支持心率监测、消息提醒、运动追踪等功能",
    "price": 1299.00,
    "stock": 99,
    "category_id": 4,  # 手机数码分类
    "image_url": "https://loremflickr.com/400/400/watch,smartwatch"  # 图片链接写法
}

# 调用 B 端商品创建接口
create_resp = requests.post(
    f"{BASE_URL}/api/shop/admin/products",
    json=product_data,
    headers=headers
)
print(f"   状态码: {create_resp.status_code}")
if create_resp.status_code == 200:
    result = create_resp.json()
    print(f"   ✅ 商品创建成功！")
    product = result["data"]["product"]
    print(f"   商品ID: {product['id']}")
    print(f"   商品名称: {product['name']}")
    print(f"   价格: ¥{product['price']}")
    print(f"   库存: {product['stock']}")
    print(f"   图片链接: {product['image_url']}")
else:
    print(f"   ❌ 创建失败: {json.dumps(create_resp.json(), indent=2, ensure_ascii=False)}")

# 再创建一个不同类型的商品做演示
print("\n" + "=" * 70)
print("3. 创建第二个商品（用不同图片源）...")
product_data2 = {
    "name": "复古蓝牙音箱",
    "description": "经典复古设计，支持蓝牙5.0，超长续航",
    "price": 399.00,
    "stock": 50,
    "category_id": 4,
    "image_url": "https://picsum.photos/400/400?random=123"  # 另一个图片服务
}
create_resp2 = requests.post(
    f"{BASE_URL}/api/shop/admin/products",
    json=product_data2,
    headers=headers
)
if create_resp2.status_code == 200:
    product2 = create_resp2.json()["data"]["product"]
    print(f"   ✅ 第二个商品创建成功！")
    print(f"   商品ID: {product2['id']}")

# 获取商品列表验证
print("\n" + "=" * 70)
print("4. 获取商品列表验证...")
list_resp = requests.get(
    f"{BASE_URL}/api/shop/admin/products",
    headers=headers
)
if list_resp.status_code == 200:
    products = list_resp.json()["data"]["products"]
    print(f"   ✅ 当前共有 {len(products)} 个商品！")
    print("\n商品列表:")
    for p in products[-3:]:
        print(f"   - [{p['id']}] {p['name']} - ¥{p['price']}")

print("\n" + "=" * 70)
print("✅ 测试完成！")
print("=" * 70)
print("\n📋 完整的 B 端发布商品请求示例：")
print("URL: POST http://localhost:8080/api/shop/admin/products")
print("Headers:")
print("  Content-Type: application/json")
print("  Authorization: Bearer <your-token>")
print("Body (JSON):")
print(json.dumps({
    "name": "商品名称",
    "description": "商品描述",
    "price": 999.0,
    "stock": 100,
    "category_id": 4,
    "image_url": "https://picsum.photos/400/400"
}, indent=2, ensure_ascii=False))
