from fastapi import APIRouter, Depends, Path
from pydantic import BaseModel
from typing import Any
from domain.logistics import LogisticsService
from domain.users.models import User
from apps.auth.dependencies import get_current_user
from common.exceptions import NotFoundError
from common.logger import logger

router = APIRouter(prefix="/orders/{order_id}/logistics", tags=["物流接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


@router.get("", response_model=ApiResponse)
async def get_order_logistics(
    order_id: int = Path(..., description="订单ID"),
    current_user: User = Depends(get_current_user)
):
    """查询订单物流信息"""
    logger.info(f"Getting logistics for order {order_id} - user: {current_user.id}")

    logistics_info = LogisticsService.get_logistics_by_order_id(order_id)

    if not logistics_info:
        raise NotFoundError("Logistics information not found")

    return ApiResponse(
        code=0,
        message="success",
        data=logistics_info.to_dict()
    )
