from datetime import datetime
from typing import Optional, List, Dict, Any
from decimal import Decimal


class OrderItem:
    def __init__(
        self,
        id: int,
        order_id: int,
        product_id: Optional[int],
        product_name: str,
        price: Decimal,
        quantity: int,
        created_at: Optional[datetime] = None
    ):
        self.id = id
        self.order_id = order_id
        self.product_id = product_id
        self.product_name = product_name
        self.price = price
        self.quantity = quantity
        self.created_at = created_at

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'product_name': self.product_name,
            'price': float(self.price),
            'quantity': self.quantity,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Order:
    def __init__(
        self,
        id: int,
        user_id: Optional[int],
        total_amount: Decimal,
        status: str,
        address: Optional[str] = None,
        phone: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        items: Optional[List[OrderItem]] = None
    ):
        self.id = id
        self.user_id = user_id
        self.total_amount = total_amount
        self.status = status
        self.address = address
        self.phone = phone
        self.created_at = created_at
        self.updated_at = updated_at
        self.items = items or []

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'total_amount': float(self.total_amount),
            'status': self.status,
            'address': self.address,
            'phone': self.phone,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'items': [item.to_dict() for item in self.items]
        }
