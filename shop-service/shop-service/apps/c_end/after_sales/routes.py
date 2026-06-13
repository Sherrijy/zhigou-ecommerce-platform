from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from typing import Any, Optional, List
from domain.after_sales import AfterSaleService
from domain.users.models import User
from apps.auth.dependencies import get_current_user
from common.logger import logger

router = APIRouter(prefix="/after-sales", tags=["售后接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


class CreateAfterSaleRequest(BaseModel):
    order_id: int = Field(..., description="订单ID")
    type: str = Field(..., description="售后类型: refund/return/exchange")
    reason: Optional[str] = Field(None, description="售后原因")


@router.post("", response_model=ApiResponse)
async def create_after_sale(
    request: CreateAfterSaleRequest,
    current_user: User = Depends(get_current_user)
):
    """申请售后"""
    logger.info(f"Creating after-sale request - user: {current_user.id}, order: {request.order_id}")

    after_sale = AfterSaleService.create_after_sale(
        user_id=current_user.id,
        order_id=request.order_id,
        type=request.type,
        reason=request.reason
    )

    return ApiResponse(
        code=0,
        message="success",
        data=after_sale.to_dict()
    )


@router.get("", response_model=ApiResponse)
async def get_after_sales(
    current_user: User = Depends(get_current_user)
):
    """查询售后进度列表"""
    logger.info(f"Getting after-sale requests - user: {current_user.id}")

    after_sales = AfterSaleService.get_after_sales_by_user_id(current_user.id)

    return ApiResponse(
        code=0,
        message="success",
        data=[request.to_dict() for request in after_sales]
    )
