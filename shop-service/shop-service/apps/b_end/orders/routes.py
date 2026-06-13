from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from domain.orders import OrderService
from domain.users import User
from apps.auth.dependencies import get_current_admin_user
from common.exceptions import NotFoundError
from common.logger import logger

router = APIRouter(prefix="/orders", tags=["订单管理"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Optional[Any] = None


class OrderListData(BaseModel):
    orders: List[Dict[str, Any]]
    page: int
    size: int
    total: int


@router.get("", response_model=ApiResponse)
async def get_all_orders(
    status: Optional[str] = Query(None, description="订单状态过滤"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_admin_user)
):
    """获取所有订单（支持状态过滤和分页）"""
    logger.info(f"Getting all orders for admin - status: {status}, page: {page}, size: {size}")
    
    orders, total = OrderService.get_all_orders(
        status=status,
        page=page,
        size=size
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data=OrderListData(
            orders=[o.to_dict() for o in orders],
            page=page,
            size=size,
            total=total
        ).dict()
    )


@router.get("/{order_id}", response_model=ApiResponse)
async def get_order_detail(
    order_id: int,
    current_user: User = Depends(get_current_admin_user)
):
    """获取订单详情"""
    logger.info(f"Getting order detail for admin - order_id: {order_id}")
    
    order = OrderService.get_order_by_id_admin(order_id)
    
    if not order:
        raise NotFoundError("Order not found")
    
    return ApiResponse(
        code=0,
        message="success",
        data=order.to_dict()
    )
