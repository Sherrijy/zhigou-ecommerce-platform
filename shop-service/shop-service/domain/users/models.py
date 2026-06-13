from datetime import datetime
from typing import Optional


class User:
    def __init__(
        self,
        id: int,
        email: str,
        password_hash: str,
        username: str,
        role: str = 'user',
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.email = email
        self.password_hash = password_hash
        self.username = username
        self.role = role
        self.created_at = created_at
        self.updated_at = updated_at
    
    def to_dict(self, exclude_password: bool = True) -> dict:
        result = {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        if not exclude_password:
            result['password_hash'] = self.password_hash
        return result
