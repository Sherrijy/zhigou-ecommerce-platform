from datetime import datetime
from typing import Optional, Dict, Any, List


def _format_time(value: Optional[Any]) -> Optional[str]:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


class LogisticsRecord:
    def __init__(
        self,
        id: int,
        order_id: int,
        status: str,
        description: Optional[str],
        location: Optional[str],
        created_at: Optional[datetime] = None
    ):
        self.id = id
        self.order_id = order_id
        self.status = status
        self.description = description
        self.location = location
        self.created_at = created_at

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'order_id': self.order_id,
            'status': self.status,
            'status_text': self._get_status_text(),
            'description': self.description,
            'location': self.location,
            'created_at': _format_time(self.created_at)
        }

    def _get_status_text(self) -> str:
        status_map = {
            'picked_up': '已揽件',
            'in_transit': '运输中',
            'out_for_delivery': '派送中',
            'delivered': '已签收'
        }
        return status_map.get(self.status, self.status)


class LogisticsInfo:
    def __init__(
        self,
        order_id: int,
        tracking_number: Optional[str] = None,
        carrier: Optional[str] = None,
        current_status: Optional[str] = None,
        current_location: Optional[str] = None,
        estimated_delivery: Optional[datetime] = None,
        timeline: Optional[List[LogisticsRecord]] = None
    ):
        self.order_id = order_id
        self.tracking_number = tracking_number or f"SF{order_id:010d}"
        self.carrier = carrier or '顺丰速运'
        self.current_status = current_status
        self.current_location = current_location
        self.estimated_delivery = estimated_delivery
        self.timeline = timeline or []

    def to_dict(self) -> Dict[str, Any]:
        return {
            'order_id': self.order_id,
            'tracking_number': self.tracking_number,
            'carrier': self.carrier,
            'current_status': self.current_status,
            'current_status_text': self._get_status_text(),
            'current_location': self.current_location,
            'estimated_delivery': _format_time(self.estimated_delivery),
            'timeline': [record.to_dict() for record in self.timeline]
        }

    def _get_status_text(self) -> str:
        status_map = {
            'picked_up': '已揽件',
            'in_transit': '运输中',
            'out_for_delivery': '派送中',
            'delivered': '已签收'
        }
        return status_map.get(self.current_status, self.current_status or '待发货')
