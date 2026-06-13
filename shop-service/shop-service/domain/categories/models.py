from datetime import datetime
from typing import Optional, List


class Category:
    def __init__(
        self,
        id: int,
        name: str,
        parent_id: Optional[int] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.name = name
        self.parent_id = parent_id
        self.created_at = created_at
        self.updated_at = updated_at
        self.children: List['Category'] = []

    def to_dict(self, include_children: bool = True) -> dict:
        result = {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        if include_children and self.children:
            result['children'] = [child.to_dict(include_children=True) for child in self.children]
        return result
