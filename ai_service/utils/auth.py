import os
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

JWT_SECRET = os.getenv("JWT_SECRET", "your-jwt-secret-change-in-production")
bearer_scheme = HTTPBearer()


def extract_user_from_token(authorization: str) -> dict:
    """从 Authorization Header 解码用户 JWT。"""
    if not authorization:
        raise ValueError("缺失 Authorization Header")
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise ValueError("Authorization 格式错误，应为 Bearer <token>")
    token = parts[1]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_id = payload.get("user_id")
        if user_id is None:
            raise ValueError("Token 无效：缺少 user_id")
        return {
            "user_id": int(user_id),
            "email": payload.get("email", ""),
            "role": payload.get("role", "user"),
        }
    except jwt.ExpiredSignatureError:
        raise ValueError("Token 已过期")
    except jwt.InvalidTokenError:
        raise ValueError("Token 无效")


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    try:
        return extract_user_from_token(f"Bearer {credentials.credentials}")
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
