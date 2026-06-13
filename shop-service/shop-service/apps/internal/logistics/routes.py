
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from apps.auth.dependencies import verify_internal_token
from infrastructure.database import get_db
from common.exceptions import DatabaseError
from common.logger import logger

router = APIRouter(prefix="/logistics", tags=["物流查询接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


def get_logistics_by_order(order_id: int):
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            query = """
                SELECT id, order_id, tracking_number, carrier, status,
                       current_location, estimated_delivery, timeline, created_at, updated_at
                FROM shop.logistics_records WHERE order_id = %s
                ORDER BY created_at ASC
            """
            cursor.execute(query, (order_id,))
            rows = cursor.fetchall()
            records = []
            for row in rows:
                records.append({
                    'id': row[0],
                    'order_id': row[1],
                    'tracking_number': row[2],
                    'carrier': row[3],
                    'status': row[4],
                    'current_location': row[5],
                    'estimated_delivery': row[6].isoformat() if row[6] else None,
                    'timeline': row[7] if row[7] else [],
                    'created_at': row[8].isoformat() if row[8] else None,
                    'updated_at': row[9].isoformat() if row[9] else None,
                })
            return records
    except Exception as e:
        logger.error(f"Failed to get logistics by order {order_id}: {str(e)}")
        raise DatabaseError("Database error when fetching logistics records")


@router.get("", response_model=ApiResponse, dependencies=[Depends(verify_internal_token)])
async def get_logistics(
    order_id: int = Query(..., description="订单ID")
):
    """查询订单物流信息"""
    logger.info(f"Internal API: Getting logistics - order_id: {order_id}")
    records = get_logistics_by_order(order_id)
    return ApiResponse(
        code=0,
        message="success",
        data=records
    )
