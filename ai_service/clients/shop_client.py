import os
from typing import Any, Optional

import httpx

SHOP_BASE_URL = os.getenv("SHOP_INTERNAL_URL", "http://localhost:8001").rstrip("/")
INTERNAL_TOKEN = os.getenv("INTERNAL_API_TOKEN", "your-internal-token-change-in-production")
INTERNAL_PREFIX = "/api/shop/internal"


class ShopClientError(Exception):
    """shop-service 调用失败。"""

    def __init__(self, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code


class ShopInternalClient:
    """shop-service 内部接口 HTTP 客户端。"""

    def __init__(self, timeout: float = 5.0):
        self._client = httpx.Client(timeout=timeout)
        self._headers = {"X-Internal-Token": INTERNAL_TOKEN}

    def _url(self, path: str) -> str:
        return f"{SHOP_BASE_URL}{INTERNAL_PREFIX}{path}"

    def _get(self, path: str, params: Optional[dict] = None) -> dict:
        try:
            r = self._client.get(self._url(path), params=params, headers=self._headers)
            r.raise_for_status()
            body = r.json()
        except httpx.HTTPError as e:
            raise ShopClientError(f"HTTP 请求失败: {e}") from e

        if body.get("code", -1) != 0:
            raise ShopClientError(body.get("message", "shop API error"))
        return body.get("data") or {}

    def get_orders(self, user_id: int, page: int = 1, size: int = 20) -> dict:
        return self._get("/orders", {"user_id": user_id, "page": page, "size": size})

    def get_order_detail(self, order_id: int) -> dict:
        return self._get(f"/orders/{order_id}")

    def get_logistics(self, order_id: int) -> Any:
        return self._get("/logistics", {"order_id": order_id})

    def get_after_sales(self, user_id: int, page: int = 1, size: int = 20) -> dict:
        return self._get("/after-sales", {"user_id": user_id, "page": page, "size": size})

    def search_products(self, keyword: str, page: int = 1, size: int = 20) -> dict:
        return self._get("/products/search", {"keyword": keyword, "page": page, "size": size})

    def close(self):
        self._client.close()


_client: Optional[ShopInternalClient] = None


def get_shop_client() -> ShopInternalClient:
    global _client
    if _client is None:
        _client = ShopInternalClient()
    return _client
