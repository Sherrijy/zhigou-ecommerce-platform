
from datetime import datetime
from typing import Optional, Dict, Any
from decimal import Decimal


class PaymentRecord:
    def __init__(
        self,
        id: int,
        order_id: Optional[int],
        amount: Decimal,
        payment_method: Optional[str] = None,
        status: str = 'pending',
        transaction_id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.order_id = order_id
        self.amount = amount
        self.payment_method = payment_method
        self.status = status
        self.transaction_id = transaction_id
        self.created_at = created_at
        self.updated_at = updated_at

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'order_id': self.order_id,
            'amount': float(self.amount),
            'payment_method': self.payment_method,
            'status': self.status,
            'status_text': self._get_status_text(),
            'transaction_id': self.transaction_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def _get_status_text(self) -> str:
        status_map = {
            'pending': '待支付',
            'processing': '处理中',
            'success': '支付成功',
            'failed': '支付失败',
            'refunded': '已退款'
        }
        return status_map.get(self.status, self.status)
