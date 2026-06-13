import json
from typing import Optional

from clients.shop_client import ShopClientError, get_shop_client


def query_orders(user_id: int, page: int = 1, size: int = 10) -> str:
    try:
        data = get_shop_client().get_orders(user_id=user_id, page=page, size=size)
        return json.dumps(data, ensure_ascii=False, indent=2)
    except ShopClientError as e:
        return f"ERROR: 订单查询失败 - {e}"


def query_order_detail(order_id: int) -> str:
    try:
        data = get_shop_client().get_order_detail(order_id=order_id)
        return json.dumps(data, ensure_ascii=False, indent=2)
    except ShopClientError as e:
        return f"ERROR: 订单详情查询失败 - {e}"


def extract_order_id(text: str) -> Optional[int]:
    import re

    patterns = [
        r"#?(\d{1,10})",
        r"订单[号\s]*(\d+)",
        r"order[_\s]*(\d+)",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return int(m.group(1))
    return None
