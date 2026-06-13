from datetime import datetime
from typing import Optional, Dict, Any


class AfterSaleRequest:
    def __init__(
        self,
        id: int,
        order_id: int,
        user_id: int,
        type: str,
        reason: Optional[str],
        status: str,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.order_id = order_id
        self.user_id = user_id
        self.type = type
        self.reason = reason
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'order_id': self.order_id,
            'user_id': self.user_id,
            'type': self.type,
            'type_text': self._get_type_text(),
            'reason': self.reason,
            'status': self.status,
            'status_text': self._get_status_text(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def _get_status_text(self) -> str:
        status_map = {
            'pending': '待审核',
            'approved': '已通过',
            'rejected': '已拒绝',
            'completed': '已完成'
        }
        return status_map.get(self.status, self.status)

    def _get_type_text(self) -> str:
        type_map = {
            'refund': '仅退款',
            'return': '退货退款',
            'exchange': '换货'
        }
        return type_map.get(self.type, self.type)
