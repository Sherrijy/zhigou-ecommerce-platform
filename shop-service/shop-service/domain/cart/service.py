from typing import List, Optional
from decimal import Decimal
from infrastructure.database import get_db
from common.exceptions import DatabaseError, NotFoundError, BusinessError
from common.logger import logger
from .models import CartItem, CartItemWithProduct


class CartService:
    @staticmethod
    def get_cart(user_id: int) -> List[CartItemWithProduct]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                query = """
                    SELECT ci.id, ci.user_id, ci.product_id, ci.quantity, 
                           ci.created_at, ci.updated_at,
                           p.name, p.description, p.price, p.stock, p.status, p.image_url,
                           c.name as category_name
                    FROM shop.cart_items ci
                    JOIN shop.products p ON ci.product_id = p.id
                    LEFT JOIN shop.categories c ON p.category_id = c.id
                    WHERE ci.user_id = %s
                    ORDER BY ci.created_at DESC
                """
                
                cursor.execute(query, (user_id,))
                rows = cursor.fetchall()
                
                cart_items = []
                for row in rows:
                    cart_item = CartItemWithProduct(
                        id=row[0],
                        user_id=row[1],
                        product_id=row[2],
                        quantity=row[3],
                        created_at=row[4],
                        updated_at=row[5],
                        product_name=row[6],
                        product_description=row[7],
                        product_price=Decimal(str(row[8])) if row[8] else None,
                        product_stock=row[9],
                        product_status=row[10],
                        product_image_url=row[11],
                        category_name=row[12]
                    )
                    cart_items.append(cart_item)
                
                return cart_items
        except Exception as e:
            logger.error(f"Failed to get cart for user {user_id}: {str(e)}")
            raise DatabaseError("Database error when fetching cart")

    @staticmethod
    def add_to_cart(user_id: int, product_id: int, quantity: int = 1) -> CartItemWithProduct:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT id, name, price, stock, status FROM shop.products WHERE id = %s",
                    (product_id,)
                )
                product = cursor.fetchone()
                
                if not product:
                    raise NotFoundError("Product not found")
                
                if product[4] != 'on_sale':
                    raise BusinessError("Product is not available for sale")
                
                if quantity <= 0:
                    raise BusinessError("Quantity must be greater than 0")
                
                if quantity > product[3]:
                    raise BusinessError(f"Insufficient stock. Only {product[3]} items available")
                
                cursor.execute("""
                    INSERT INTO shop.cart_items (user_id, product_id, quantity)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (user_id, product_id)
                    DO UPDATE SET 
                        quantity = cart_items.quantity + EXCLUDED.quantity,
                        updated_at = CURRENT_TIMESTAMP
                    RETURNING id, user_id, product_id, quantity, created_at, updated_at
                """, (user_id, product_id, quantity))
                
                cart_item_row = cursor.fetchone()
                
                cursor.execute("""
                    SELECT ci.id, ci.user_id, ci.product_id, ci.quantity, 
                           ci.created_at, ci.updated_at,
                           p.name, p.description, p.price, p.stock, p.status, p.image_url,
                           c.name as category_name
                    FROM shop.cart_items ci
                    JOIN shop.products p ON ci.product_id = p.id
                    LEFT JOIN shop.categories c ON p.category_id = c.id
                    WHERE ci.id = %s
                """, (cart_item_row[0],))
                
                row = cursor.fetchone()
                
                return CartItemWithProduct(
                    id=row[0],
                    user_id=row[1],
                    product_id=row[2],
                    quantity=row[3],
                    created_at=row[4],
                    updated_at=row[5],
                    product_name=row[6],
                    product_description=row[7],
                    product_price=Decimal(str(row[8])) if row[8] else None,
                    product_stock=row[9],
                    product_status=row[10],
                    product_image_url=row[11],
                    category_name=row[12]
                )
        except (NotFoundError, BusinessError):
            raise
        except Exception as e:
            logger.error(f"Failed to add to cart: {str(e)}")
            raise DatabaseError("Database error when adding to cart")

    @staticmethod
    def update_cart_item(user_id: int, product_id: int, quantity: int) -> CartItemWithProduct:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT id, name, price, stock, status FROM shop.products WHERE id = %s",
                    (product_id,)
                )
                product = cursor.fetchone()
                
                if not product:
                    raise NotFoundError("Product not found")
                
                if quantity <= 0:
                    raise BusinessError("Quantity must be greater than 0")
                
                if quantity > product[3]:
                    raise BusinessError(f"Insufficient stock. Only {product[3]} items available")
                
                cursor.execute("""
                    UPDATE shop.cart_items 
                    SET quantity = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = %s AND product_id = %s
                    RETURNING id
                """, (quantity, user_id, product_id))
                
                updated = cursor.fetchone()
                if not updated:
                    raise NotFoundError("Cart item not found")
                
                cursor.execute("""
                    SELECT ci.id, ci.user_id, ci.product_id, ci.quantity, 
                           ci.created_at, ci.updated_at,
                           p.name, p.description, p.price, p.stock, p.status, p.image_url,
                           c.name as category_name
                    FROM shop.cart_items ci
                    JOIN shop.products p ON ci.product_id = p.id
                    LEFT JOIN shop.categories c ON p.category_id = c.id
                    WHERE ci.id = %s
                """, (updated[0],))
                
                row = cursor.fetchone()
                
                return CartItemWithProduct(
                    id=row[0],
                    user_id=row[1],
                    product_id=row[2],
                    quantity=row[3],
                    created_at=row[4],
                    updated_at=row[5],
                    product_name=row[6],
                    product_description=row[7],
                    product_price=Decimal(str(row[8])) if row[8] else None,
                    product_stock=row[9],
                    product_status=row[10],
                    product_image_url=row[11],
                    category_name=row[12]
                )
        except (NotFoundError, BusinessError):
            raise
        except Exception as e:
            logger.error(f"Failed to update cart item: {str(e)}")
            raise DatabaseError("Database error when updating cart item")

    @staticmethod
    def remove_from_cart(user_id: int, product_id: int) -> None:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    DELETE FROM shop.cart_items 
                    WHERE user_id = %s AND product_id = %s
                """, (user_id, product_id))
                
                if cursor.rowcount == 0:
                    raise NotFoundError("Cart item not found")
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to remove from cart: {str(e)}")
            raise DatabaseError("Database error when removing from cart")
