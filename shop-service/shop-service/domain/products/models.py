from datetime import datetime
from typing import Optional, Dict, Any
from decimal import Decimal


class Product:
    def __init__(
        self,
        id: int,
        name: str,
        description: Optional[str],
        price: Decimal,
        stock: int,
        category_id: Optional[int],
        status: str,
        image_url: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        category_name: Optional[str] = None
    ):
        self.id = id
        self.name = name
        self.description = description
        self.price = price
        self.stock = stock
        self.category_id = category_id
        self.status = status
        self.image_url = image_url
        self.created_at = created_at
        self.updated_at = updated_at
        self.category_name = category_name

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': float(self.price),
            'stock': self.stock,
            'category_id': self.category_id,
            'category_name': self.category_name,
            'image_url': self.image_url,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
