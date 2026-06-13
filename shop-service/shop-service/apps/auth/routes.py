from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, Field
from datetime import datetime
import jwt
import os

from apps.auth.service import AuthService
from apps.auth.dependencies import get_current_user, blacklist_token
from domain.users.models import User
from common.logger import logger

router = APIRouter(prefix="/api/shop/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6)
    nickname: str = Field(..., min_length=1, max_length=100)


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str


class AuthResponse(BaseModel):
    code: int
    message: str
    data: dict


@router.post("/register", response_model=AuthResponse)
async def register(request: RegisterRequest):
    logger.info(f"Register attempt for email: {request.email}")
    user, token = AuthService.register(request.email, request.password, request.nickname)
    logger.info(f"User registered successfully: {user.id}")
    
    return AuthResponse(
        code=0,
        message="success",
        data={
            "user": user.to_dict(),
            "token": token
        }
    )


@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest):
    logger.info(f"Login attempt for email: {request.email}")
    user, token = AuthService.login(request.email, request.password)
    logger.info(f"User logged in successfully: {user.id}")
    
    return AuthResponse(
        code=0,
        message="success",
        data={
            "user": user.to_dict(),
            "token": token
        }
    )


@router.get("/me", response_model=AuthResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return AuthResponse(
        code=0,
        message="success",
        data={
            "user": current_user.to_dict()
        }
    )


@router.post("/logout", response_model=AuthResponse)
async def logout(
    current_user: User = Depends(get_current_user),
    authorization: str = Header(None)
):
    logger.info(f"Logout attempt for user: {current_user.id}")
    
    if authorization and authorization.startswith("Bearer "):
        token = authorization[7:]
        secret_key = os.getenv("JWT_SECRET", "your-jwt-secret-change-in-production")
        try:
            payload = jwt.decode(token, secret_key, algorithms=["HS256"])
            expires_at = datetime.fromtimestamp(payload.get("exp", 0))
            blacklist_token(token, expires_at)
        except Exception as e:
            logger.error(f"Failed to blacklist token: {str(e)}")
    
    return AuthResponse(
        code=0,
        message="success",
        data={
            "message": "Logout successful. Please remove the token from your client."
        }
    )
