from datetime import datetime
from typing import Optional, Dict, Any
from decimal import Decimal


class CartItem:
    def __init__(
        self,
        id: int,
        user_id: int,
        product_id: int,
        quantity: int,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.user_id = user_id
        self.product_id = product_id
        self.quantity = quantity
        self.created_at = created_at
        self.updated_at = updated_at


class CartItemWithProduct:
    def __init__(
        self,
        id: int,
        user_id: int,
        product_id: int,
        quantity: int,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        product_name: Optional[str] = None,
        product_description: Optional[str] = None,
        product_price: Optional[Decimal] = None,
        product_stock: Optional[int] = None,
        product_status: Optional[str] = None,
        product_image_url: Optional[str] = None,
        category_name: Optional[str] = None
    ):
        self.id = id
        self.user_id = user_id
        self.product_id = product_id
        self.quantity = quantity
        self.created_at = created_at
        self.updated_at = updated_at
        self.product_name = product_name
        self.product_description = product_description
        self.product_price = product_price
        self.product_stock = product_stock
        self.product_status = product_status
        self.product_image_url = product_image_url
        self.category_name = category_name

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'product_id': self.product_id,
            'quantity': self.quantity,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'product': {
                'id': self.product_id,
                'name': self.product_name,
                'description': self.product_description,
                'price': float(self.product_price) if self.product_price else None,
                'stock': self.product_stock,
                'status': self.product_status,
                'image_url': self.product_image_url,
                'category_name': self.category_name
            }
        }
