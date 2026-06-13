import os
from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

from domain.users.models import User
from domain.users.service import UserService
from infrastructure.redis_client import get_redis
from common.exceptions import AuthenticationError, PermissionDeniedError
from common.logger import logger

security = HTTPBearer()

BLACKLIST_PREFIX = "token_blacklist:"


def verify_internal_token(x_internal_token: Optional[str] = Header(None)):
    expected_token = os.getenv("INTERNAL_API_TOKEN")
    if not expected_token:
        raise AuthenticationError("Internal token not configured")
    
    if not x_internal_token or x_internal_token != expected_token:
        raise AuthenticationError("Invalid internal token")
    
    return True


def create_access_token(user: User) -> str:
    secret_key = os.getenv("JWT_SECRET", "your-jwt-secret-change-in-production")
    expiration_hours = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))
    
    payload = {
        "user_id": user.id,
        "email": user.email,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(hours=expiration_hours)
    }
    
    return jwt.encode(payload, secret_key, algorithm="HS256")


def blacklist_token(token: str, expires_at: datetime) -> None:
    redis_client = get_redis()
    ttl = int((expires_at - datetime.utcnow()).total_seconds())
    if ttl > 0:
        redis_client.setex(f"{BLACKLIST_PREFIX}{token}", ttl, "blacklisted")
        logger.info(f"Token blacklisted: {token[:20]}...")


def is_token_blacklisted(token: str) -> bool:
    redis_client = get_redis()
    return redis_client.get(f"{BLACKLIST_PREFIX}{token}") is not None


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    secret_key = os.getenv("JWT_SECRET", "your-jwt-secret-change-in-production")
    
    try:
        token = credentials.credentials
        
        if is_token_blacklisted(token):
            raise AuthenticationError("Token has been revoked")
        
        payload = jwt.decode(token, secret_key, algorithms=["HS256"])
        
        user_id = payload.get("user_id")
        if not user_id:
            raise AuthenticationError("Invalid token payload")
        
        user = UserService.get_user_by_id(user_id)
        if not user:
            raise AuthenticationError("User not found")
        
        return user
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Token has expired")
    except jwt.InvalidTokenError as e:
        logger.error(f"Invalid token: {str(e)}")
        raise AuthenticationError("Invalid token")


def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise PermissionDeniedError("Admin access required")
    return current_user
