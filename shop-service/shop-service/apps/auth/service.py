from domain.users.models import User
from domain.users.service import UserService
from apps.auth.dependencies import create_access_token
from common.exceptions import AuthenticationError, BusinessError
from common.logger import logger


class AuthService:
    @staticmethod
    def register(email: str, password: str, nickname: str) -> tuple[User, str]:
        user = UserService.create_user(email, password, nickname)
        token = create_access_token(user)
        return user, token
    
    @staticmethod
    def login(email: str, password: str) -> tuple[User, str]:
        user = UserService.get_user_by_email(email)
        
        if not user:
            raise AuthenticationError("Invalid email or password")
        
        if not UserService.verify_password(password, user.password_hash):
            raise AuthenticationError("Invalid email or password")
        
        token = create_access_token(user)
        return user, token
