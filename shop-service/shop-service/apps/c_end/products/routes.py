from fastapi import APIRouter, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from domain.products import ProductService
from domain.categories import CategoryService
from common.exceptions import NotFoundError
from common.logger import logger

router = APIRouter(prefix="/products", tags=["商品接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


class ProductListData(BaseModel):
    products: List[Dict[str, Any]]
    hot_products: List[Dict[str, Any]]
    page: int
    size: int
    total: int


@router.get("", response_model=ApiResponse)
async def get_product_list(
    category_id: Optional[int] = Query(None, description="分类ID（包含子分类）"),
    keyword: Optional[str] = Query(None, description="搜索关键词（商品名称模糊匹配）"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量")
):
    """获取商品列表，同时返回热门商品"""
    logger.info(f"Getting product list - category_id: {category_id}, keyword: {keyword}, page: {page}, size: {size}")
    
    category_ids = None
    if category_id:
        category_ids = CategoryService.get_category_and_subcategory_ids(category_id)
    
    products, total = ProductService.get_products(
        category_ids=category_ids,
        keyword=keyword,
        page=page,
        size=size
    )
    
    hot_products = ProductService.get_hot_products()
    
    return ApiResponse(
        code=0,
        message="success",
        data=ProductListData(
            products=[p.to_dict() for p in products],
            hot_products=[p.to_dict() for p in hot_products],
            page=page,
            size=size,
            total=total
        ).dict()
    )


@router.get("/{product_id}", response_model=ApiResponse)
async def get_product_detail(product_id: int):
    """获取商品详情"""
    logger.info(f"Getting product detail - product_id: {product_id}")
    
    product = ProductService.get_product_by_id(product_id)
    
    if not product:
        raise NotFoundError("Product not found or not available")
    
    return ApiResponse(
        code=0,
        message="success",
        data=product.to_dict()
    )
