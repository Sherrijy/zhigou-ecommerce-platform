
from fastapi import APIRouter, Depends, Path
from pydantic import BaseModel
from typing import Any
from apps.auth.dependencies import verify_internal_token
from domain.users.service import UserService
from common.exceptions import NotFoundError
from common.logger import logger

router = APIRouter(prefix="/users", tags=["用户查询接口"])


class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any


@router.get("/{user_id}", response_model=ApiResponse, dependencies=[Depends(verify_internal_token)])
async def get_user(
    user_id: int = Path(..., description="用户ID")
):
    """查询用户基本信息"""
    logger.info(f"Internal API: Getting user - user_id: {user_id}")
    user = UserService.get_user_by_id(user_id)
    if not user:
        raise NotFoundError("User not found")
    return ApiResponse(
        code=0,
        message="success",
        data=user.to_dict()
    )
