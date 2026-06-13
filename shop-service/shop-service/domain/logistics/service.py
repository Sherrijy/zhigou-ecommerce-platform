from typing import Optional, List
from datetime import datetime, timedelta
from infrastructure.database import get_db
from common.exceptions import DatabaseError
from common.logger import logger
from .models import LogisticsRecord, LogisticsInfo


class LogisticsService:
    @staticmethod
    def get_logistics_by_order_id(order_id: int) -> Optional[LogisticsInfo]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                query = """
                    SELECT id, order_id, tracking_number, carrier, status,
                           current_location, estimated_delivery, timeline,
                           created_at, updated_at
                    FROM logistics_records
                    WHERE order_id = %s
                    ORDER BY created_at DESC
                    LIMIT 1
                """
                cursor.execute(query, (order_id,))
                row = cursor.fetchone()

                if not row:
                    return LogisticsService._generate_demo_logistics(order_id)

                timeline = row[7] or []
                records = []
                for index, item in enumerate(timeline, start=1):
                    record = LogisticsRecord(
                        id=item.get("id", index),
                        order_id=item.get("order_id", row[1]),
                        status=item.get("status", row[4]),
                        description=item.get("description"),
                        location=item.get("location"),
                        created_at=item.get("created_at")
                    )
                    records.append(record)

                return LogisticsInfo(
                    order_id=order_id,
                    tracking_number=row[2],
                    carrier=row[3],
                    current_status=row[4],
                    current_location=row[5],
                    estimated_delivery=row[6],
                    timeline=records
                )
        except Exception as e:
            logger.error(f"Failed to get logistics for order {order_id}: {str(e)}")
            raise DatabaseError("Database error when fetching logistics")

    @staticmethod
    def _generate_demo_logistics(order_id: int) -> LogisticsInfo:
        """生成演示物流数据"""
        now = datetime.now()
        timeline = [
            LogisticsRecord(
                id=1,
                order_id=order_id,
                status='picked_up',
                description='快递员已揽件',
                location='北京市朝阳区',
                created_at=now - timedelta(days=2, hours=3)
            ),
            LogisticsRecord(
                id=2,
                order_id=order_id,
                status='in_transit',
                description='快件已到达北京转运中心',
                location='北京市大兴区',
                created_at=now - timedelta(days=2, hours=1)
            ),
            LogisticsRecord(
                id=3,
                order_id=order_id,
                status='in_transit',
                description='快件已发往上海转运中心',
                location='北京市大兴区',
                created_at=now - timedelta(days=1, hours=18)
            ),
            LogisticsRecord(
                id=4,
                order_id=order_id,
                status='in_transit',
                description='快件已到达上海转运中心',
                location='上海市浦东新区',
                created_at=now - timedelta(hours=12)
            ),
            LogisticsRecord(
                id=5,
                order_id=order_id,
                status='out_for_delivery',
                description='快件正在派送中',
                location='上海市浦东新区',
                created_at=now - timedelta(hours=2)
            )
        ]

        return LogisticsInfo(
            order_id=order_id,
            tracking_number=f"SF{order_id:010d}",
            carrier='顺丰速运',
            current_status='out_for_delivery',
            current_location='上海市浦东新区',
            estimated_delivery=now + timedelta(hours=4),
            timeline=timeline
        )
