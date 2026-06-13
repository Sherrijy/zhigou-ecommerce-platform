
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from apps.auth.dependencies import get_current_user
from domain.users.models import User
from domain.orders import OrderService
from domain.payments import PaymentService
from common.exceptions import NotFoundError
from common.logger import logger

router = APIRouter(prefix="/orders", tags=["订单接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


class CreateOrderRequest(BaseModel):
    address: str
    phone: Optional[str] = None


class OrderListData(BaseModel):
    orders: List[Dict[str, Any]]
    page: int
    size: int
    total: int


class PaymentResultData(BaseModel):
    order: Dict[str, Any]
    payment: Dict[str, Any]


@router.post("", response_model=ApiResponse)
async def create_order(
    request: CreateOrderRequest,
    current_user: User = Depends(get_current_user)
):
    """创建订单"""
    logger.info(f"Creating order for user {current_user.id}")
    
    order = OrderService.create_order(
        user_id=current_user.id,
        address=request.address,
        phone=request.phone
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data=order.to_dict()
    )


@router.get("", response_model=ApiResponse)
async def get_order_list(
    status: Optional[str] = Query(None, description="订单状态过滤"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user)
):
    """获取订单列表"""
    logger.info(f"Getting orders for user {current_user.id}, status: {status}")
    
    orders, total = OrderService.get_orders(
        user_id=current_user.id,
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
    current_user: User = Depends(get_current_user)
):
    """获取订单详情"""
    logger.info(f"Getting order detail for order {order_id}, user {current_user.id}")
    
    order = OrderService.get_order_by_id(order_id=order_id, user_id=current_user.id)
    
    if not order:
        raise NotFoundError("Order not found")
    
    return ApiResponse(
        code=0,
        message="success",
        data=order.to_dict()
    )


@router.post("/{order_id}/pay", response_model=ApiResponse)
async def pay_order(
    order_id: int,
    payment_method: str = Query("alipay", description="支付方式"),
    current_user: User = Depends(get_current_user)
):
    """模拟支付订单"""
    logger.info(f"Paying order {order_id} for user {current_user.id}")
    
    payment, order = PaymentService.create_payment(
        order_id=order_id,
        user_id=current_user.id,
        payment_method=payment_method
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data=PaymentResultData(
            order=order.to_dict(),
            payment=payment.to_dict()
        ).dict()
    )


@router.post("/{order_id}/cancel", response_model=ApiResponse)
async def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_user)
):
    """取消订单"""
    logger.info(f"Cancelling order {order_id} for user {current_user.id}")
    
    order = OrderService.cancel_order(
        order_id=order_id,
        user_id=current_user.id
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data=order.to_dict()
    )
