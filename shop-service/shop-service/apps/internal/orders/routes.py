
from fastapi import APIRouter, Depends, Query, Path
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from apps.auth.dependencies import verify_internal_token
from infrastructure.database import get_db
from common.exceptions import NotFoundError, DatabaseError
from common.logger import logger
from decimal import Decimal

router = APIRouter(prefix="/orders", tags=["订单查询接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


class OrderListData(BaseModel):
    orders: List[Dict[str, Any]]
    page: int
    size: int
    total: int


def get_orders_by_user(user_id: int, page: int = 1, size: int = 20):
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            count_query = "SELECT COUNT(*) FROM shop.orders WHERE user_id = %s"
            cursor.execute(count_query, (user_id,))
            total = cursor.fetchone()[0]
            offset = (page - 1) * size
            query = """
                SELECT id, user_id, total_amount, status, address, phone, created_at, updated_at
                FROM shop.orders WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """
            cursor.execute(query, (user_id, size, offset))
            rows = cursor.fetchall()
            orders = []
            for row in rows:
                orders.append({
                    'id': row[0],
                    'user_id': row[1],
                    'total_amount': float(row[2]),
                    'status': row[3],
                    'address': row[4],
                    'phone': row[5],
                    'created_at': row[6].isoformat() if row[6] else None,
                    'updated_at': row[7].isoformat() if row[7] else None
                })
            return orders, total
    except Exception as e:
        logger.error(f"Failed to get orders by user {user_id}: {str(e)}")
        raise DatabaseError("Database error when fetching orders")


def get_order_detail(order_id: int):
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            query = """
                SELECT id, user_id, total_amount, status, address, phone, created_at, updated_at
                FROM shop.orders WHERE id = %s
            """
            cursor.execute(query, (order_id,))
            row = cursor.fetchone()
            if not row:
                return None
            order = {
                'id': row[0],
                'user_id': row[1],
                'total_amount': float(row[2]),
                'status': row[3],
                'address': row[4],
                'phone': row[5],
                'created_at': row[6].isoformat() if row[6] else None,
                'updated_at': row[7].isoformat() if row[7] else None
            }
            items_query = """
                SELECT id, order_id, product_id, product_name, price, quantity, created_at
                FROM shop.order_items WHERE order_id = %s
            """
            cursor.execute(items_query, (order_id,))
            items_rows = cursor.fetchall()
            items = []
            for item_row in items_rows:
                items.append({
                    'id': item_row[0],
                    'order_id': item_row[1],
                    'product_id': item_row[2],
                    'product_name': item_row[3],
                    'price': float(item_row[4]),
                    'quantity': item_row[5],
                    'created_at': item_row[6].isoformat() if item_row[6] else None
                })
            order['items'] = items
            return order
    except Exception as e:
        logger.error(f"Failed to get order detail {order_id}: {str(e)}")
        raise DatabaseError("Database error when fetching order detail")


@router.get("", response_model=ApiResponse, dependencies=[Depends(verify_internal_token)])
async def get_orders(
    user_id: int = Query(..., description="用户ID"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量")
):
    """查询用户订单列表"""
    logger.info(f"Internal API: Getting orders - user_id: {user_id}, page: {page}, size: {size}")
    orders, total = get_orders_by_user(user_id, page, size)
    return ApiResponse(
        code=0,
        message="success",
        data=OrderListData(
            orders=orders,
            page=page,
            size=size,
            total=total
        ).dict()
    )


@router.get("/{order_id}", response_model=ApiResponse, dependencies=[Depends(verify_internal_token)])
async def get_order_by_id(
    order_id: int = Path(..., description="订单ID")
):
    """查询订单详情"""
    logger.info(f"Internal API: Getting order detail - order_id: {order_id}")
    order = get_order_detail(order_id)
    if not order:
        raise NotFoundError("Order not found")
    return ApiResponse(
        code=0,
        message="success",
        data=order
    )
