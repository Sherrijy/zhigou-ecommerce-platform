
from fastapi import APIRouter, Depends, Query, Path
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from apps.auth.dependencies import verify_internal_token
from domain.products.service import ProductService
from common.exceptions import NotFoundError
from common.logger import logger

router = APIRouter(prefix="/products", tags=["商品查询接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


class ProductSearchData(BaseModel):
    products: List[Dict[str, Any]]
    page: int
    size: int
    total: int


@router.get("/search", response_model=ApiResponse, dependencies=[Depends(verify_internal_token)])
async def search_products(
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量")
):
    """关键词搜索商品"""
    logger.info(f"Internal API: Searching products - keyword: {keyword}, page: {page}, size: {size}")
    products, total = ProductService.get_products(
        keyword=keyword,
        page=page,
        size=size,
        only_on_sale=False
    )
    return ApiResponse(
        code=0,
        message="success",
        data=ProductSearchData(
            products=[p.to_dict() for p in products],
            page=page,
            size=size,
            total=total
        ).dict()
    )


@router.get("/{product_id}", response_model=ApiResponse, dependencies=[Depends(verify_internal_token)])
async def get_product(
    product_id: int = Path(..., description="商品ID")
):
    """查询商品详情"""
    logger.info(f"Internal API: Getting product - product_id: {product_id}")
    product = ProductService.get_product_by_id(product_id, only_on_sale=False)
    if not product:
        raise NotFoundError("Product not found")
    return ApiResponse(
        code=0,
        message="success",
        data=product.to_dict()
    )
