from typing import Optional
import bcrypt

from domain.users.models import User
from infrastructure.database import get_db
from common.exceptions import NotFoundError, BusinessError, DatabaseError
from common.logger import logger


class UserService:
    @staticmethod
    def get_user_by_email(email: str) -> Optional[User]:
        with get_db() as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, email, password, nickname, role, created_at, updated_at FROM users WHERE email = %s",
                    (email,)
                )
                row = cursor.fetchone()
                if row:
                    return User(
                        id=row[0],
                        email=row[1],
                        password_hash=row[2],
                        username=row[3],
                        role=row[4],
                        created_at=row[5],
                        updated_at=row[6]
                    )
                return None
            except Exception as e:
                logger.error(f"Failed to get user by email: {str(e)}")
                raise DatabaseError("Database error when fetching user")
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        with get_db() as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, email, password, nickname, role, created_at, updated_at FROM users WHERE id = %s",
                    (user_id,)
                )
                row = cursor.fetchone()
                if row:
                    return User(
                        id=row[0],
                        email=row[1],
                        password_hash=row[2],
                        username=row[3],
                        role=row[4],
                        created_at=row[5],
                        updated_at=row[6]
                    )
                return None
            except Exception as e:
                logger.error(f"Failed to get user by id: {str(e)}")
                raise DatabaseError("Database error when fetching user")
    
    @staticmethod
    def create_user(email: str, password: str, nickname: str) -> User:
        if len(password) < 6:
            raise BusinessError("Password must be at least 6 characters")
        
        existing_user = UserService.get_user_by_email(email)
        if existing_user:
            raise BusinessError("Email already exists")
        
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        with get_db() as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (email, password, nickname, role) VALUES (%s, %s, %s, 'user') RETURNING id, created_at, updated_at",
                    (email, password_hash, nickname)
                )
                conn.commit()
                row = cursor.fetchone()
                return User(
                    id=row[0],
                    email=email,
                    password_hash=password_hash,
                    username=nickname,
                    role='user',
                    created_at=row[1],
                    updated_at=row[2]
                )
            except Exception as e:
                conn.rollback()
                logger.error(f"Failed to create user: {str(e)}")
                raise DatabaseError("Database error when creating user")
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
