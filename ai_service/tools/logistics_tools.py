import json
from typing import Optional

from clients.shop_client import ShopClientError, get_shop_client
from tools.order_tools import extract_order_id


def query_logistics(user_id: int, order_id: Optional[int] = None, user_message: str = "") -> str:
    try:
        client = get_shop_client()
        if order_id is None and user_message:
            order_id = extract_order_id(user_message)
        if order_id is None:
            orders_data = client.get_orders(user_id=user_id, page=1, size=5)
            orders = orders_data.get("orders") or []
            if not orders:
                return "未找到您的订单，无法查询物流。"
            order_id = orders[0]["id"]

        data = client.get_logistics(order_id=order_id)
        if not data:
            return f"订单 {order_id} 暂无物流记录。"
        return json.dumps({"order_id": order_id, "logistics": data}, ensure_ascii=False, indent=2)
    except ShopClientError as e:
        return f"ERROR: 物流查询失败 - {e}"
