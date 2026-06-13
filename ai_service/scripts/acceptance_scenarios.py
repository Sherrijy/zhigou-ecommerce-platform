"""验收场景：需 shop-service:8001 与 ai-service:8002 已启动。"""
import json
import os
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent))

SHOP_URL = os.getenv("SHOP_URL", "http://localhost:8001")
AI_URL = os.getenv("AI_URL", "http://localhost:8002")
DEMO_EMAIL = os.getenv("DEMO_EMAIL", "demo@shop.local")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "admin123")


def login() -> str:
    r = httpx.post(
        f"{SHOP_URL}/api/shop/auth/login",
        json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD},
        timeout=15,
    )
    r.raise_for_status()
    body = r.json()
    if body.get("code", 0) != 0:
        raise RuntimeError(f"登录失败: {body.get('message')}")
    token = body.get("data", {}).get("token")
    if not token:
        raise RuntimeError(f"登录失败: {body}")
    return token


def chat(token: str, message: str) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    r = httpx.post(
        f"{AI_URL}/api/ai/chat",
        json={"message": message},
        headers=headers,
        timeout=60,
    )
    r.raise_for_status()
    return r.json()


def main():
    print("登录 shop-service...")
    token = login()
    scenarios = [
        ("订单查询", "我的订单发货了吗？"),
        ("物流跟踪", "快递到哪了？"),
        ("售后咨询", "我买的衣服不合身，怎么退货？"),
        ("兜底测试", "今天天气怎么样？"),
    ]
    for name, msg in scenarios:
        print(f"\n=== {name} ===")
        print(f"用户: {msg}")
        resp = chat(token, msg)
        print(f"路由: {resp.get('route')}")
        print(f"回复: {resp.get('answer', '')[:300]}...")
    print("\n验收脚本执行完成。")


if __name__ == "__main__":
    main()
