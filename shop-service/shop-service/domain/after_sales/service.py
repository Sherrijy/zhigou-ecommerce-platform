from typing import List, Optional
from infrastructure.database import get_db
from common.exceptions import DatabaseError, NotFoundError, BusinessError
from common.logger import logger
from .models import AfterSaleRequest


class AfterSaleService:
    @staticmethod
    def create_after_sale(
        user_id: int,
        order_id: int,
        type: str,
        reason: Optional[str] = None
    ) -> AfterSaleRequest:
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT id, user_id, status
                    FROM orders
                    WHERE id = %s
                """, (order_id,))
                order_row = cursor.fetchone()

                if not order_row:
                    raise NotFoundError("Order not found")

                if order_row[1] != user_id:
                    raise NotFoundError("Order not found")

                if order_row[2] != 'paid':
                    raise BusinessError("Only paid orders can apply for after-sales service")

                cursor.execute("""
                    INSERT INTO after_sale_requests (order_id, user_id, type, reason, status, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, 'pending', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    RETURNING id, created_at, updated_at
                """, (order_id, user_id, type, reason))

                result = cursor.fetchone()
                conn.commit()

                return AfterSaleRequest(
                    id=result[0],
                    order_id=order_id,
                    user_id=user_id,
                    type=type,
                    reason=reason,
                    status='pending',
                    created_at=result[1],
                    updated_at=result[2]
                )
        except (NotFoundError, BusinessError):
            raise
        except Exception as e:
            logger.error(f"Failed to create after-sale request: {str(e)}")
            raise DatabaseError("Database error when creating after-sale request")

    @staticmethod
    def get_after_sales_by_user_id(user_id: int) -> List[AfterSaleRequest]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT id, order_id, user_id, type, reason, status, created_at, updated_at
                    FROM after_sale_requests
                    WHERE user_id = %s
                    ORDER BY created_at DESC
                """, (user_id,))

                rows = cursor.fetchall()

                requests = []
                for row in rows:
                    request = AfterSaleRequest(
                        id=row[0],
                        order_id=row[1],
                        user_id=row[2],
                        type=row[3],
                        reason=row[4],
                        status=row[5],
                        created_at=row[6],
                        updated_at=row[7]
                    )
                    requests.append(request)

                return requests
        except Exception as e:
            logger.error(f"Failed to get after-sale requests for user {user_id}: {str(e)}")
            raise DatabaseError("Database error when fetching after-sale requests")

    @staticmethod
    def get_after_sale_by_id(after_sale_id: int, user_id: int) -> Optional[AfterSaleRequest]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT id, order_id, user_id, type, reason, status, created_at, updated_at
                    FROM after_sale_requests
                    WHERE id = %s AND user_id = %s
                """, (after_sale_id, user_id))

                row = cursor.fetchone()

                if not row:
                    return None

                return AfterSaleRequest(
                    id=row[0],
                    order_id=row[1],
                    user_id=row[2],
                    type=row[3],
                    reason=row[4],
                    status=row[5],
                    created_at=row[6],
                    updated_at=row[7]
                )
        except Exception as e:
            logger.error(f"Failed to get after-sale request {after_sale_id}: {str(e)}")
            raise DatabaseError("Database error when fetching after-sale request")
