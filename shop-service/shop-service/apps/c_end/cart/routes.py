from fastapi import APIRouter, Depends, Body, Path
from pydantic import BaseModel, Field
from typing import List, Dict, Any
from domain.cart import CartService
from apps.auth.dependencies import get_current_user
from domain.users.models import User
from common.logger import logger

router = APIRouter(prefix="/cart", tags=["购物车接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


class AddToCartRequest(BaseModel):
    product_id: int = Field(..., description="商品ID")
    quantity: int = Field(1, ge=1, description="数量（默认1）")


class UpdateCartRequest(BaseModel):
    quantity: int = Field(..., ge=1, description="数量")


@router.get("", response_model=ApiResponse)
async def get_cart(current_user: User = Depends(get_current_user)):
    """获取当前用户的购物车"""
    logger.info(f"Getting cart for user {current_user.id}")
    
    cart_items = CartService.get_cart(current_user.id)
    
    return ApiResponse(
        code=0,
        message="success",
        data=[item.to_dict() for item in cart_items]
    )


@router.post("", response_model=ApiResponse)
async def add_to_cart(
    request: AddToCartRequest,
    current_user: User = Depends(get_current_user)
):
    """添加商品到购物车"""
    logger.info(f"Adding to cart - user: {current_user.id}, product: {request.product_id}, quantity: {request.quantity}")
    
    cart_item = CartService.add_to_cart(
        user_id=current_user.id,
        product_id=request.product_id,
        quantity=request.quantity
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data=cart_item.to_dict()
    )


@router.put("/{product_id}", response_model=ApiResponse)
async def update_cart_item(
    product_id: int = Path(..., description="商品ID"),
    request: UpdateCartRequest = Body(...),
    current_user: User = Depends(get_current_user)
):
    """修改购物车商品数量"""
    logger.info(f"Updating cart item - user: {current_user.id}, product: {product_id}, quantity: {request.quantity}")
    
    cart_item = CartService.update_cart_item(
        user_id=current_user.id,
        product_id=product_id,
        quantity=request.quantity
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data=cart_item.to_dict()
    )


@router.delete("/{product_id}", response_model=ApiResponse)
async def remove_from_cart(
    product_id: int = Path(..., description="商品ID"),
    current_user: User = Depends(get_current_user)
):
    """删除购物车商品"""
    logger.info(f"Removing from cart - user: {current_user.id}, product: {product_id}")
    
    CartService.remove_from_cart(
        user_id=current_user.id,
        product_id=product_id
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data=None
    )
