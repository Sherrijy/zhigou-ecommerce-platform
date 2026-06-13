from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from domain.categories import CategoryService
from domain.users import User
from apps.auth.dependencies import get_current_admin_user
from common.logger import logger

router = APIRouter(prefix="/categories", tags=["分类管理"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Optional[dict] = None


class CategoryCreateRequest(BaseModel):
    name: str
    parent_id: Optional[int] = None


class CategoryUpdateRequest(BaseModel):
    name: Optional[str] = None
    parent_id: Optional[int] = None


@router.get("", response_model=ApiResponse)
async def get_all_categories(
    current_user: User = Depends(get_current_admin_user)
):
    """获取所有分类（平铺）"""
    logger.info("Getting all categories for admin")
    categories = CategoryService.get_all_categories_flat()
    
    return ApiResponse(
        code=0,
        message="success",
        data={"categories": [cat.to_dict(include_children=False) for cat in categories]}
    )


@router.post("", response_model=ApiResponse)
async def create_category(
    request: CategoryCreateRequest,
    current_user: User = Depends(get_current_admin_user)
):
    """创建分类"""
    logger.info(f"Creating category: {request.name}")
    category = CategoryService.create_category(request.name, request.parent_id)
    
    return ApiResponse(
        code=0,
        message="success",
        data={"category": category.to_dict(include_children=False)}
    )


@router.put("/{category_id}", response_model=ApiResponse)
async def update_category(
    category_id: int,
    request: CategoryUpdateRequest,
    current_user: User = Depends(get_current_admin_user)
):
    """更新分类"""
    logger.info(f"Updating category: {category_id}")
    category = CategoryService.update_category(
        category_id, 
        request.name, 
        request.parent_id
    )
    
    return ApiResponse(
        code=0,
        message="success",
        data={"category": category.to_dict(include_children=False)}
    )


@router.delete("/{category_id}", response_model=ApiResponse)
async def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_admin_user)
):
    """删除分类"""
    logger.info(f"Deleting category: {category_id}")
    CategoryService.delete_category(category_id)
    
    return ApiResponse(
        code=0,
        message="success",
        data=None
    )
