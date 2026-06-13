#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis 缓存效果演示脚本
用于视频录制时展示缓存命中、缓存失效等效果
"""
import sys
import json
import time
import requests

# 设置输出编码
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8080"


def print_separator(title="", char="="):
    """打印分隔线"""
    if title:
        print(f"\n{char * 70}")
        print(f"  {title}")
        print(f"{char * 70}")
    else:
        print(f"\n{char * 70}")


def login_as_admin():
    """管理员登录"""
    print_separator("1. 管理员登录")
    login_data = {"email": "admin@example.com", "password": "admin123"}
    resp = requests.post(f"{BASE_URL}/api/shop/auth/login", json=login_data)
    if resp.status_code == 200:
        token = resp.json()["data"]["token"]
        print(f"✅ 登录成功！")
        return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    else:
        print(f"❌ 登录失败: {resp.text}")
        sys.exit(1)


def clear_redis_cache(headers):
    """通过修改商品来清除缓存"""
    print_separator("2. 清除现有缓存（修改一个商品）")
    # 获取商品列表
    list_resp = requests.get(f"{BASE_URL}/api/shop/admin/products", headers=headers)
    if list_resp.status_code == 200:
        products = list_resp.json()["data"]["products"]
        if products:
            product_id = products[0]["id"]
            # 轻微修改商品来触发缓存清除
            update_data = {"stock": products[0]["stock"]}
            resp = requests.put(
                f"{BASE_URL}/api/shop/admin/products/{product_id}",
                json=update_data,
                headers=headers
            )
            if resp.status_code == 200:
                print("✅ 缓存已清除（通过更新商品触发）")
                return
    print("⚠️  无法清除缓存，继续演示...")


def test_hot_products_first_time():
    """第一次请求热门商品（缓存未命中）"""
    print_separator("3. 第一次请求热门商品（缓存未命中）")
    print("\n📌 预期：Cache miss，从数据库读取并写入Redis")
    print("💡 请在旁边的终端观察日志输出！\n")
    
    start_time = time.time()
    resp = requests.get(f"{BASE_URL}/api/shop/products")
    elapsed = time.time() - start_time
    
    if resp.status_code == 200:
        data = resp.json()["data"]
        print(f"✅ 请求成功！耗时: {elapsed:.3f}秒")
        print(f"   商品数量: {len(data['products'])}")
        print(f"   热门商品: {len(data['hot_products'])}个")
        print("\n📝 请检查终端日志，应该看到：Cache miss for key: hot:products:list")
        return data
    else:
        print(f"❌ 请求失败: {resp.text}")
        return None


def test_hot_products_cached():
    """第二次请求热门商品（缓存命中）"""
    print_separator("4. 第二次请求热门商品（缓存命中）")
    print("\n📌 预期：Cache hit，直接从Redis返回，速度更快")
    print("💡 请在旁边的终端观察日志输出！\n")
    
    start_time = time.time()
    resp = requests.get(f"{BASE_URL}/api/shop/products")
    elapsed = time.time() - start_time
    
    if resp.status_code == 200:
        data = resp.json()["data"]
        print(f"✅ 请求成功！耗时: {elapsed:.3f}秒")
        print(f"   商品数量: {len(data['products'])}")
        print(f"   热门商品: {len(data['hot_products'])}个")
        print("\n📝 请检查终端日志，应该看到：Cache hit for key: hot:products:list")
        return data
    else:
        print(f"❌ 请求失败: {resp.text}")
        return None


def test_product_detail_first_time():
    """第一次请求商品详情（缓存未命中）"""
    print_separator("5. 第一次请求商品详情（缓存未命中）")
    
    # 先获取一个商品ID
    list_resp = requests.get(f"{BASE_URL}/api/shop/products")
    if list_resp.status_code != 200:
        print("❌ 获取商品列表失败")
        return
    
    products = list_resp.json()["data"]["products"]
    if not products:
        print("❌ 没有商品")
        return
    
    product_id = products[0]["id"]
    print(f"\n📌 测试商品ID: {product_id}")
    print("💡 请在旁边的终端观察日志输出！\n")
    
    start_time = time.time()
    resp = requests.get(f"{BASE_URL}/api/shop/products/{product_id}")
    elapsed = time.time() - start_time
    
    if resp.status_code == 200:
        product = resp.json()["data"]
        print(f"✅ 请求成功！耗时: {elapsed:.3f}秒")
        print(f"   商品名称: {product['name']}")
        print(f"   价格: ¥{product['price']}")
        print("\n📝 请检查终端日志，应该看到：Cache miss for key: product:{product_id}")
        return product_id
    else:
        print(f"❌ 请求失败: {resp.text}")
        return None


def test_product_detail_cached(product_id):
    """第二次请求商品详情（缓存命中）"""
    print_separator("6. 第二次请求商品详情（缓存命中）")
    print("\n📌 预期：Cache hit，直接从Redis返回")
    print("💡 请在旁边的终端观察日志输出！\n")
    
    start_time = time.time()
    resp = requests.get(f"{BASE_URL}/api/shop/products/{product_id}")
    elapsed = time.time() - start_time
    
    if resp.status_code == 200:
        product = resp.json()["data"]
        print(f"✅ 请求成功！耗时: {elapsed:.3f}秒")
        print(f"   商品名称: {product['name']}")
        print("\n📝 请检查终端日志，应该看到：Cache hit for key: product:{product_id}")
    else:
        print(f"❌ 请求失败: {resp.text}")


def test_cache_invalidation(headers):
    """测试缓存失效"""
    print_separator("7. 测试缓存失效（更新商品）")
    
    # 先获取一个商品
    list_resp = requests.get(f"{BASE_URL}/api/shop/admin/products", headers=headers)
    if list_resp.status_code != 200:
        print("❌ 获取商品列表失败")
        return
    
    products = list_resp.json()["data"]["products"]
    if not products:
        print("❌ 没有商品")
        return
    
    product = products[0]
    product_id = product["id"]
    original_name = product["name"]
    
    print(f"\n📌 当前商品: {original_name}")
    print(f"   即将修改为: {original_name} (已更新)")
    print("💡 修改后缓存会被清除，下次请求会重新从数据库读取！\n")
    
    # 修改商品
    update_data = {"name": f"{original_name} (已更新)"}
    resp = requests.put(
        f"{BASE_URL}/api/shop/admin/products/{product_id}",
        json=update_data,
        headers=headers
    )
    
    if resp.status_code == 200:
        print("✅ 商品已更新！缓存已失效")
        print("\n📝 请检查终端日志，应该看到：Batch cache deleted for keys")
        
        # 再次请求
        print_separator("8. 更新后再次请求商品详情（缓存再次未命中）")
        print("\n📌 预期：Cache miss，从数据库重新读取并写入缓存")
        
        start_time = time.time()
        resp2 = requests.get(f"{BASE_URL}/api/shop/products/{product_id}")
        elapsed = time.time() - start_time
        
        if resp2.status_code == 200:
            updated_product = resp2.json()["data"]
            print(f"✅ 请求成功！耗时: {elapsed:.3f}秒")
            print(f"   商品名称: {updated_product['name']}")
            print("\n📝 验证：商品名称已更新，说明确实从数据库读取了！")
            
            # 恢复原名称
            restore_data = {"name": original_name}
            requests.put(
                f"{BASE_URL}/api/shop/admin/products/{product_id}",
                json=restore_data,
                headers=headers
            )
            print(f"\n✅ 已恢复商品名称为: {original_name}")


def main():
    """主函数"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  🎬 Redis 缓存效果演示脚本".ljust(68) + "║")
    print("║" + " " * 68 + "║")
    print("║" + "  用于视频录制时展示：".ljust(68) + "║")
    print("║" + "    • 缓存未命中 (Cache miss)".ljust(68) + "║")
    print("║" + "    • 缓存命中 (Cache hit)".ljust(68) + "║")
    print("║" + "    • 缓存失效 (Invalidation)".ljust(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    
    # 检查服务是否启动
    print("\n📋 检查服务状态...")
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
    
    input("\n按 Enter 键开始演示...")
    
    # 管理员登录
    headers = login_as_admin()
    input("\n按 Enter 键继续...")
    
    # 清除缓存
    clear_redis_cache(headers)
    input("\n按 Enter 键继续...")
    
    # 第一次请求热门商品
    test_hot_products_first_time()
    input("\n按 Enter 键继续...")
    
    # 第二次请求热门商品
    test_hot_products_cached()
    input("\n按 Enter 键继续...")
    
    # 第一次请求商品详情
    product_id = test_product_detail_first_time()
    if product_id:
        input("\n按 Enter 键继续...")
        
        # 第二次请求商品详情
        test_product_detail_cached(product_id)
        input("\n按 Enter 键继续...")
        
        # 测试缓存失效
        test_cache_invalidation(headers)
    
    print_separator("✅ 演示完成！")
    print("\n📹 视频录制要点：")
    print("   1. 左侧浏览器展示API响应")
    print("   2. 右侧终端展示日志（重点看 Cache hit/miss）")
    print("   3. 可以对比两次请求的响应时间差异")
    print("\n")


if __name__ == "__main__":
    main()
