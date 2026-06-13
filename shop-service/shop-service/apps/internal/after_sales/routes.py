
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from apps.auth.dependencies import verify_internal_token
from infrastructure.database import get_db
from common.exceptions import DatabaseError
from common.logger import logger

router = APIRouter(prefix="/after-sales", tags=["售后查询接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


class AfterSaleListData(BaseModel):
    after_sales: List[Dict[str, Any]]
    page: int
    size: int
    total: int


def get_after_sales_by_user(user_id: int, page: int = 1, size: int = 20):
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            count_query = "SELECT COUNT(*) FROM shop.after_sale_requests WHERE user_id = %s"
            cursor.execute(count_query, (user_id,))
            total = cursor.fetchone()[0]
            offset = (page - 1) * size
            query = """
                SELECT id, order_id, user_id, type, reason, status, created_at, updated_at
                FROM shop.after_sale_requests WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """
            cursor.execute(query, (user_id, size, offset))
            rows = cursor.fetchall()
            after_sales = []
            for row in rows:
                after_sales.append({
                    'id': row[0],
                    'order_id': row[1],
                    'user_id': row[2],
                    'type': row[3],
                    'reason': row[4],
                    'status': row[5],
                    'created_at': row[6].isoformat() if row[6] else None,
                    'updated_at': row[7].isoformat() if row[7] else None
                })
            return after_sales, total
    except Exception as e:
        logger.error(f"Failed to get after sales by user {user_id}: {str(e)}")
        raise DatabaseError("Database error when fetching after sales")


@router.get("", response_model=ApiResponse, dependencies=[Depends(verify_internal_token)])
async def get_after_sales(
    user_id: int = Query(..., description="用户ID"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量")
):
    """查询用户售后申请列表"""
    logger.info(f"Internal API: Getting after sales - user_id: {user_id}, page: {page}, size: {size}")
    after_sales, total = get_after_sales_by_user(user_id, page, size)
    return ApiResponse(
        code=0,
        message="success",
        data=AfterSaleListData(
            after_sales=after_sales,
            page=page,
            size=size,
            total=total
        ).dict()
    )
