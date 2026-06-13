import json

from clients.shop_client import ShopClientError, get_shop_client


def query_after_sales(user_id: int, page: int = 1, size: int = 10) -> str:
    try:
        data = get_shop_client().get_after_sales(user_id=user_id, page=page, size=size)
        return json.dumps(data, ensure_ascii=False, indent=2)
    except ShopClientError as e:
        return f"ERROR: 售后查询失败 - {e}"
