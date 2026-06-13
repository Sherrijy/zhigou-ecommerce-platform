from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from decimal import Decimal
from domain.products import ProductService
from domain.users import User
from apps.auth.dependencies import get_current_admin_user
from common.exceptions import NotFoundError
from common.logger import logger

router = APIRouter(prefix="/products", tags=["商品管理"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Optional[Any] = None


class ProductListData(BaseModel):
    products: List[Dict[str, Any]]
    page: int
    size: int
    total: int


class ProductCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    stock: int
    category_id: Optional[int] = None
    image_url: Optional[str] = None


class ProductUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    category_id: Optional[int] = None
    image_url: Optional[str] = None


class ProductStatusUpdateRequest(BaseModel):
    status: str


@router.get("", response_model=ApiResponse)
async def get_products(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_admin_user)
):
    """获取商品列表（包含所有状态）"""
    logger.info(f"Getting products for admin - page: {page}, size: {size}")
    
    products, total = ProductService.get_products(
        page=page,
        size=size,
        only_on_sale=False
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data=ProductListData(
            products=[p.to_dict() for p in products],
            page=page,
            size=size,
            total=total
        ).dict()
    )


@router.get("/{product_id}", response_model=ApiResponse)
async def get_product_detail(
    product_id: int,
    current_user: User = Depends(get_current_admin_user)
):
    """获取商品详情（包含所有状态）"""
    logger.info(f"Getting product detail for admin - product_id: {product_id}")
    
    product = ProductService.get_product_by_id(product_id, only_on_sale=False)
    
    if not product:
        raise NotFoundError("Product not found")
    
    return ApiResponse(
        code=0,
        message="success",
        data=product.to_dict()
    )


@router.post("", response_model=ApiResponse)
async def create_product(
    request: ProductCreateRequest,
    current_user: User = Depends(get_current_admin_user)
):
    """创建商品"""
    logger.info(f"Creating product: {request.name}")
    
    product = ProductService.create_product(
        name=request.name,
        description=request.description,
        price=Decimal(str(request.price)),
        stock=request.stock,
        category_id=request.category_id,
        image_url=request.image_url
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data={"product": product.to_dict()}
    )


@router.put("/{product_id}", response_model=ApiResponse)
async def update_product(
    product_id: int,
    request: ProductUpdateRequest,
    current_user: User = Depends(get_current_admin_user)
):
    """更新商品"""
    logger.info(f"Updating product: {product_id}")
    
    price = Decimal(str(request.price)) if request.price is not None else None
    
    product = ProductService.update_product(
        product_id=product_id,
        name=request.name,
        description=request.description,
        price=price,
        stock=request.stock,
        category_id=request.category_id,
        image_url=request.image_url
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data={"product": product.to_dict()}
    )


@router.patch("/{product_id}/status", response_model=ApiResponse)
async def update_product_status(
    product_id: int,
    request: ProductStatusUpdateRequest,
    current_user: User = Depends(get_current_admin_user)
):
    """更新商品状态"""
    logger.info(f"Updating product status: {product_id} to {request.status}")
    
    product = ProductService.update_product_status(
        product_id=product_id,
        status=request.status
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data={"product": product.to_dict()}
    )
