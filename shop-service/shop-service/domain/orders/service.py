from typing import List, Tuple, Optional
from decimal import Decimal
from infrastructure.database import get_db
from common.exceptions import DatabaseError, NotFoundError, BusinessError
from common.logger import logger
from .models import Order, OrderItem


class OrderService:
    @staticmethod
    def create_order(user_id: int, address: str, phone: Optional[str] = None) -> Order:
        """创建订单"""
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT ci.id, ci.user_id, ci.product_id, ci.quantity,
                           p.name, p.price, p.stock, p.status
                    FROM shop.cart_items ci
                    JOIN shop.products p ON ci.product_id = p.id
                    WHERE ci.user_id = %s
                """, (user_id,))
                cart_items = cursor.fetchall()

                if not cart_items:
                    raise BusinessError("Cart is empty")

                product_ids = [item[2] for item in cart_items]
                placeholders = ','.join(['%s'] * len(product_ids))
                cursor.execute(f"""
                    SELECT id, name, price, stock, status
                    FROM shop.products
                    WHERE id IN ({placeholders})
                    FOR UPDATE
                """, product_ids)
                products = cursor.fetchall()
                product_map = {p[0]: p for p in products}

                total_amount = Decimal('0')
                order_items = []
                for cart_item in cart_items:
                    product_id = cart_item[2]
                    quantity = cart_item[3]
                    product = product_map.get(product_id)

                    if not product:
                        raise NotFoundError(f"Product {product_id} not found")
                    if product[4] != 'on_sale':
                        raise BusinessError(f"Product {product[1]} is not available")
                    if quantity > product[3]:
                        raise BusinessError(f"Insufficient stock for {product[1]}")

                    total_amount += Decimal(str(product[2])) * quantity
                    order_items.append({
                        'product_id': product_id,
                        'product_name': product[1],
                        'price': Decimal(str(product[2])),
                        'quantity': quantity
                    })

                for item in order_items:
                    cursor.execute("""
                        UPDATE shop.products
                        SET stock = stock - %s
                        WHERE id = %s
                    """, (item['quantity'], item['product_id']))

                cursor.execute("""
                    INSERT INTO shop.orders (user_id, total_amount, status, address, phone)
                    VALUES (%s, %s, 'pending', %s, %s)
                    RETURNING id, created_at, updated_at
                """, (user_id, total_amount, address, phone))
                order_row = cursor.fetchone()
                order_id = order_row[0]

                for item in order_items:
                    cursor.execute("""
                        INSERT INTO shop.order_items (order_id, product_id, product_name, price, quantity)
                        VALUES (%s, %s, %s, %s, %s)
                        RETURNING id, created_at
                    """, (order_id, item['product_id'], item['product_name'], item['price'], item['quantity']))

                cursor.execute("""
                    DELETE FROM shop.cart_items WHERE user_id = %s
                """, (user_id,))

                conn.commit()

                cursor.execute("""
                    SELECT id, user_id, total_amount, status, address, phone, created_at, updated_at
                    FROM shop.orders WHERE id = %s
                """, (order_id,))
                order_data = cursor.fetchone()

                cursor.execute("""
                    SELECT id, order_id, product_id, product_name, price, quantity, created_at
                    FROM shop.order_items WHERE order_id = %s
                """, (order_id,))
                order_items_data = cursor.fetchall()

                order_items_list = [
                    OrderItem(
                        id=oi[0],
                        order_id=oi[1],
                        product_id=oi[2],
                        product_name=oi[3],
                        price=Decimal(str(oi[4])),
                        quantity=oi[5],
                        created_at=oi[6]
                    ) for oi in order_items_data
                ]

                order = Order(
                    id=order_data[0],
                    user_id=order_data[1],
                    total_amount=Decimal(str(order_data[2])),
                    status=order_data[3],
                    address=order_data[4],
                    phone=order_data[5],
                    created_at=order_data[6],
                    updated_at=order_data[7],
                    items=order_items_list
                )

                return order
        except (NotFoundError, BusinessError):
            raise
        except Exception as e:
            logger.error(f"Failed to create order: {str(e)}")
            raise DatabaseError("Database error when creating order")

    @staticmethod
    def get_orders(user_id: int, status: Optional[str] = None, page: int = 1, size: int = 20) -> Tuple[List[Order], int]:
        """获取订单列表"""
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                query = "SELECT id, user_id, total_amount, status, address, phone, created_at, updated_at FROM shop.orders WHERE user_id = %s"
                params = [user_id]

                if status:
                    query += " AND status = %s"
                    params.append(status)

                query += " ORDER BY created_at DESC"

                cursor.execute(query, params)
                rows = cursor.fetchall()

                orders = []
                for row in rows:
                    order_id = row[0]
                    cursor.execute("""
                        SELECT id, order_id, product_id, product_name, price, quantity, created_at
                        FROM shop.order_items WHERE order_id = %s
                    """, (order_id,))
                    order_items_data = cursor.fetchall()
                    order_items_list = [
                        OrderItem(
                            id=oi[0],
                            order_id=oi[1],
                            product_id=oi[2],
                            product_name=oi[3],
                            price=Decimal(str(oi[4])),
                            quantity=oi[5],
                            created_at=oi[6]
                        ) for oi in order_items_data
                    ]

                    order = Order(
                        id=row[0],
                        user_id=row[1],
                        total_amount=Decimal(str(row[2])),
                        status=row[3],
                        address=row[4],
                        phone=row[5],
                        created_at=row[6],
                        updated_at=row[7],
                        items=order_items_list
                    )
                    orders.append(order)

                return orders, len(orders)
        except Exception as e:
            logger.error(f"Failed to get orders: {str(e)}")
            raise DatabaseError("Database error when fetching orders")

    @staticmethod
    def get_order_by_id(order_id: int, user_id: Optional[int] = None) -> Optional[Order]:
        """根据ID获取订单"""
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                if user_id:
                    cursor.execute("""
                        SELECT id, user_id, total_amount, status, address, phone, created_at, updated_at
                        FROM shop.orders WHERE id = %s AND user_id = %s
                    """, (order_id, user_id))
                else:
                    cursor.execute("""
                        SELECT id, user_id, total_amount, status, address, phone, created_at, updated_at
                        FROM shop.orders WHERE id = %s
                    """, (order_id,))
                row = cursor.fetchone()

                if not row:
                    return None

                cursor.execute("""
                    SELECT id, order_id, product_id, product_name, price, quantity, created_at
                    FROM shop.order_items WHERE order_id = %s
                """, (order_id,))
                order_items_data = cursor.fetchall()
                order_items_list = [
                    OrderItem(
                        id=oi[0],
                        order_id=oi[1],
                        product_id=oi[2],
                        product_name=oi[3],
                        price=Decimal(str(oi[4])),
                        quantity=oi[5],
                        created_at=oi[6]
                    ) for oi in order_items_data
                ]

                return Order(
                    id=row[0],
                    user_id=row[1],
                    total_amount=Decimal(str(row[2])),
                    status=row[3],
                    address=row[4],
                    phone=row[5],
                    created_at=row[6],
                    updated_at=row[7],
                    items=order_items_list
                )
        except Exception as e:
            logger.error(f"Failed to get order by id: {str(e)}")
            raise DatabaseError("Database error when fetching order")

    @staticmethod
    def update_order_status(order_id: int, status: str) -> Order:
        """更新订单状态"""
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT id, status FROM shop.orders WHERE id = %s
                """, (order_id,))
                row = cursor.fetchone()

                if not row:
                    raise NotFoundError("Order not found")

                current_status = row[1]

                allowed_transitions = {
                    'pending': ['paid', 'cancelled'],
                    'paid': ['shipped', 'refunded'],
                    'shipped': ['delivered'],
                    'delivered': ['completed'],
                    'cancelled': [],
                    'refunded': [],
                    'completed': []
                }

                if status not in allowed_transitions.get(current_status, []):
                    raise BusinessError(f"Cannot transition from {current_status} to {status}")

                cursor.execute("""
                    UPDATE shop.orders SET status = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s
                    RETURNING id, user_id, total_amount, status, address, phone, created_at, updated_at
                """, (status, order_id))
                row = cursor.fetchone()
                conn.commit()

                cursor.execute("""
                    SELECT id, order_id, product_id, product_name, price, quantity, created_at
                    FROM shop.order_items WHERE order_id = %s
                """, (order_id,))
                order_items_data = cursor.fetchall()
                order_items_list = [
                    OrderItem(
                        id=oi[0],
                        order_id=oi[1],
                        product_id=oi[2],
                        product_name=oi[3],
                        price=Decimal(str(oi[4])),
                        quantity=oi[5],
                        created_at=oi[6]
                    ) for oi in order_items_data
                ]

                return Order(
                    id=row[0],
                    user_id=row[1],
                    total_amount=Decimal(str(row[2])),
                    status=row[3],
                    address=row[4],
                    phone=row[5],
                    created_at=row[6],
                    updated_at=row[7],
                    items=order_items_list
                )
        except NotFoundError:
            raise
        except BusinessError:
            raise
        except Exception as e:
            logger.error(f"Failed to update order status: {str(e)}")
            raise DatabaseError("Database error when updating order")

    @staticmethod
    def cancel_pending_orders(timeout_minutes: int = 30):
        """取消超时未支付的订单"""
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT id FROM shop.orders
                    WHERE status = 'pending'
                    AND created_at < NOW() - INTERVAL '%s minutes'
                    FOR UPDATE
                """, (timeout_minutes,))
                order_ids = [row[0] for row in cursor.fetchall()]

                for order_id in order_ids:
                    cursor.execute("""
                        SELECT product_id, quantity FROM shop.order_items WHERE order_id = %s
                    """, (order_id,))
                    items = cursor.fetchall()

                    for product_id, quantity in items:
                        cursor.execute("""
                            UPDATE shop.products SET stock = stock + %s WHERE id = %s
                        """, (quantity, product_id))

                    cursor.execute("""
                        UPDATE shop.orders SET status = 'cancelled', cancelled_at = NOW(), updated_at = NOW() WHERE id = %s
                    """, (order_id,))

                conn.commit()
                logger.info(f"Cancelled {len(order_ids)} pending orders due to timeout")
        except Exception as e:
            logger.error(f"Failed to cancel pending orders: {str(e)}")
            raise DatabaseError("Database error when cancelling orders")

    @staticmethod
    def get_all_orders(status: Optional[str] = None, page: int = 1, size: int = 20) -> Tuple[List[Order], int]:
        """获取所有订单（B端使用）"""
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                query = "SELECT id, user_id, total_amount, status, address, phone, created_at, updated_at FROM shop.orders"
                params = []

                if status:
                    query += " WHERE status = %s"
                    params.append(status)

                query += " ORDER BY created_at DESC"

                cursor.execute(query, params)
                rows = cursor.fetchall()

                orders = []
                for row in rows:
                    order_id = row[0]
                    cursor.execute("""
                        SELECT id, order_id, product_id, product_name, price, quantity, created_at
                        FROM shop.order_items WHERE order_id = %s
                    """, (order_id,))
                    order_items_data = cursor.fetchall()
                    order_items_list = [
                        OrderItem(
                            id=oi[0],
                            order_id=oi[1],
                            product_id=oi[2],
                            product_name=oi[3],
                            price=Decimal(str(oi[4])),
                            quantity=oi[5],
                            created_at=oi[6]
                        ) for oi in order_items_data
                    ]

                    order = Order(
                        id=row[0],
                        user_id=row[1],
                        total_amount=Decimal(str(row[2])),
                        status=row[3],
                        address=row[4],
                        phone=row[5],
                        created_at=row[6],
                        updated_at=row[7],
                        items=order_items_list
                    )
                    orders.append(order)

                return orders, len(orders)
        except Exception as e:
            logger.error(f"Failed to get all orders: {str(e)}")
            raise DatabaseError("Database error when fetching orders")

    @staticmethod
    def cancel_order(order_id: int, user_id: Optional[int] = None) -> Order:
        """取消订单（用户主动取消）"""
        try:
            with get_db() as conn:
                cursor = conn.cursor()

                # 获取订单
                if user_id:
                    cursor.execute("""
                        SELECT id, status FROM shop.orders WHERE id = %s AND user_id = %s
                    """, (order_id, user_id))
                else:
                    cursor.execute("""
                        SELECT id, status FROM shop.orders WHERE id = %s
                    """, (order_id,))
                row = cursor.fetchone()

                if not row:
                    raise NotFoundError("Order not found")

                current_status = row[1]

                # 检查是否可以取消
                if current_status not in ['pending']:
                    raise BusinessError(f"Cannot cancel order with status {current_status}")

                # 获取订单项用于回滚库存
                cursor.execute("""
                    SELECT product_id, quantity FROM shop.order_items WHERE order_id = %s
                """, (order_id,))
                items = cursor.fetchall()

                # 回滚库存
                for product_id, quantity in items:
                    cursor.execute("""
                        UPDATE shop.products SET stock = stock + %s WHERE id = %s
                    """, (quantity, product_id))

                # 更新订单状态
                cursor.execute("""
                    UPDATE shop.orders 
                    SET status = 'cancelled', cancelled_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP 
                    WHERE id = %s
                    RETURNING id, user_id, total_amount, status, address, phone, created_at, updated_at
                """, (order_id,))
                order_data = cursor.fetchone()
                conn.commit()

                # 获取订单项
                cursor.execute("""
                    SELECT id, order_id, product_id, product_name, price, quantity, created_at
                    FROM shop.order_items WHERE order_id = %s
                """, (order_id,))
                order_items_data = cursor.fetchall()
                order_items_list = [
                    OrderItem(
                        id=oi[0],
                        order_id=oi[1],
                        product_id=oi[2],
                        product_name=oi[3],
                        price=Decimal(str(oi[4])),
                        quantity=oi[5],
                        created_at=oi[6]
                    ) for oi in order_items_data
                ]

                return Order(
                    id=order_data[0],
                    user_id=order_data[1],
                    total_amount=Decimal(str(order_data[2])),
                    status=order_data[3],
                    address=order_data[4],
                    phone=order_data[5],
                    created_at=order_data[6],
                    updated_at=order_data[7],
                    items=order_items_list
                )
        except NotFoundError:
            raise
        except BusinessError:
            raise
        except Exception as e:
            logger.error(f"Failed to cancel order: {str(e)}")
            raise DatabaseError("Database error when cancelling order")

    @staticmethod
    def get_order_by_id_admin(order_id: int) -> Optional[Order]:
        """根据ID获取订单（B端使用）"""
        return OrderService.get_order_by_id(order_id)
