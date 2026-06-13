
from typing import Optional
from decimal import Decimal
from datetime import datetime, timedelta
import uuid
import json
from infrastructure.database import get_db
from common.exceptions import DatabaseError, NotFoundError, BusinessError
from common.logger import logger
from .models import PaymentRecord
from domain.orders.models import Order


class PaymentService:
    @staticmethod
    def create_payment(
        order_id: int,
        user_id: int,
        payment_method: str = 'alipay'
    ) -> tuple[PaymentRecord, Order]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT id, user_id, total_amount, status, address, phone, created_at, updated_at
                    FROM orders WHERE id = %s FOR UPDATE
                """, (order_id,))
                order_row = cursor.fetchone()
                
                if not order_row:
                    raise NotFoundError("Order not found")
                if order_row[1] != user_id:
                    raise BusinessError("Not authorized to pay this order")
                if order_row[3] != 'pending':
                    raise BusinessError("Only pending orders can be paid")
                
                order = Order(
                    id=order_row[0],
                    user_id=order_row[1],
                    total_amount=Decimal(str(order_row[2])),
                    status=order_row[3],
                    address=order_row[4],
                    phone=order_row[5],
                    created_at=order_row[6],
                    updated_at=order_row[7]
                )
                
                transaction_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO payment_records (order_id, amount, method, status, transaction_id)
                    VALUES (%s, %s, %s, 'success', %s)
                    RETURNING id, created_at, updated_at
                """, (order_id, order.total_amount, payment_method, transaction_id))
                payment_row = cursor.fetchone()
                
                cursor.execute("""
                    UPDATE orders SET status = 'paid', paid_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s RETURNING updated_at
                """, (order_id,))
                order_updated_at = cursor.fetchone()[0]
                order.status = 'paid'
                order.updated_at = order_updated_at
                
                now = datetime.now()
                timeline = [
                    {
                        "id": 1,
                        "order_id": order_id,
                        "status": "picked_up",
                        "status_text": "已揽件",
                        "description": "快递员已揽件",
                        "location": "仓库",
                        "created_at": now.isoformat(),
                    },
                    {
                        "id": 2,
                        "order_id": order_id,
                        "status": "in_transit",
                        "status_text": "运输中",
                        "description": "快件已到达转运中心",
                        "location": "转运中心",
                        "created_at": (now + timedelta(hours=2)).isoformat(),
                    },
                    {
                        "id": 3,
                        "order_id": order_id,
                        "status": "out_for_delivery",
                        "status_text": "派送中",
                        "description": "快递员正在派送",
                        "location": "派送站",
                        "created_at": (now + timedelta(days=1)).isoformat(),
                    },
                    {
                        "id": 4,
                        "order_id": order_id,
                        "status": "delivered",
                        "status_text": "已签收",
                        "description": "快件已签收",
                        "location": order.address or "签收地址",
                        "created_at": (now + timedelta(days=1, hours=4)).isoformat(),
                    },
                ]

                cursor.execute("""
                    INSERT INTO logistics_records (
                        order_id, tracking_number, carrier, status,
                        current_location, estimated_delivery, timeline
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
                """, (
                    order_id,
                    f"SF{order_id:010d}",
                    "顺丰速运",
                    "out_for_delivery",
                    "派送站",
                    now + timedelta(days=1, hours=4),
                    json.dumps(timeline),
                ))
                
                payment = PaymentRecord(
                    id=payment_row[0],
                    order_id=order_id,
                    amount=order.total_amount,
                    payment_method=payment_method,
                    status='success',
                    transaction_id=transaction_id,
                    created_at=payment_row[1],
                    updated_at=payment_row[2]
                )
                
                return payment, order
        except Exception as e:
            logger.error(f"Failed to create payment: {str(e)}")
            raise DatabaseError("Database error when creating payment")

    @staticmethod
    def get_payment_by_order_id(order_id: int) -> Optional[PaymentRecord]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT id, order_id, amount, method, status, transaction_id, created_at, updated_at
                    FROM payment_records WHERE order_id = %s ORDER BY created_at DESC LIMIT 1
                """, (order_id,))
                row = cursor.fetchone()
                
                if not row:
                    return None
                
                return PaymentRecord(
                    id=row[0],
                    order_id=row[1],
                    amount=Decimal(str(row[2])),
                    payment_method=row[3],
                    status=row[4],
                    transaction_id=row[5],
                    created_at=row[6],
                    updated_at=row[7]
                )
        except Exception as e:
            logger.error(f"Failed to get payment by order id {order_id}: {str(e)}")
            raise DatabaseError("Database error when fetching payment")
