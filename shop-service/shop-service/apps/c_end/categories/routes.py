from fastapi import APIRouter
from pydantic import BaseModel
from domain.categories import CategoryService
from common.logger import logger

router = APIRouter(prefix="/categories", tags=["分类接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: list


@router.get("", response_model=ApiResponse)
async def get_category_tree():
    """获取完整的分类树"""
    logger.info("Getting category tree")
    categories = CategoryService.get_all_categories()
    
    return ApiResponse(
        code=0,
        message="success",
        data=[cat.to_dict(include_children=True) for cat in categories]
    )
