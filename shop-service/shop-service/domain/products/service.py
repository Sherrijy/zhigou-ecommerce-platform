import time
from typing import List, Optional, Tuple
from decimal import Decimal
from datetime import datetime
from infrastructure.database import get_db
from common.exceptions import DatabaseError, NotFoundError, BusinessError
from common.logger import logger
from common.cache import CacheService
from .models import Product


class ProductService:
    @staticmethod
    def get_products(
        category_ids: Optional[List[int]] = None,
        keyword: Optional[str] = None,
        page: int = 1,
        size: int = 20,
        only_on_sale: bool = True
    ) -> Tuple[List[Product], int]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                query = """
                    SELECT p.id, p.name, p.description, p.price, p.stock, 
                           p.category_id, p.status, p.image_url, p.created_at, p.updated_at,
                           c.name as category_name
                    FROM shop.products p
                    LEFT JOIN shop.categories c ON p.category_id = c.id
                    WHERE 1=1
                """
                params = []
                
                if only_on_sale:
                    query += " AND p.status = 'on_sale'"
                
                if category_ids:
                    placeholders = ','.join(['%s'] * len(category_ids))
                    query += f" AND p.category_id IN ({placeholders})"
                    params.extend(category_ids)
                
                if keyword:
                    query += " AND p.name ILIKE %s"
                    params.append(f"%{keyword}%")
                
                count_query = query.replace("SELECT p.id, p.name, p.description, p.price, p.stock, p.category_id, p.status, p.image_url, p.created_at, p.updated_at, c.name as category_name", "SELECT COUNT(*)")
                cursor.execute(count_query, params)
                total = cursor.fetchone()[0]
                
                query += " ORDER BY p.created_at DESC LIMIT %s OFFSET %s"
                offset = (page - 1) * size
                params.extend([size, offset])
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                products = []
                for row in rows:
                    product = Product(
                        id=row[0],
                        name=row[1],
                        description=row[2],
                        price=Decimal(str(row[3])),
                        stock=row[4],
                        category_id=row[5],
                        status=row[6],
                        image_url=row[7],
                        created_at=row[8],
                        updated_at=row[9],
                        category_name=row[10]
                    )
                    products.append(product)
                
                return products, total
        except Exception as e:
            logger.error(f"Failed to get products: {str(e)}")
            raise DatabaseError("Database error when fetching products")

    @staticmethod
    def get_hot_products(limit: int = 5) -> List[Product]:
        cache_key = "hot:products:list"
        
        cached_data = CacheService.get_cached_data(cache_key)
        if cached_data:
            products = []
            for item in cached_data:
                product = Product(
                    id=item['id'],
                    name=item['name'],
                    description=item['description'],
                    price=Decimal(str(item['price'])),
                    stock=item['stock'],
                    category_id=item['category_id'],
                    status=item['status'],
                    image_url=item.get('image_url'),  # 修复：添加 image_url 字段
                    created_at=datetime.fromisoformat(item['created_at']) if item['created_at'] else None,
                    updated_at=datetime.fromisoformat(item['updated_at']) if item['updated_at'] else None,
                    category_name=item['category_name']
                )
                products.append(product)
            return products
        
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                query = """
                    SELECT p.id, p.name, p.description, p.price, p.stock, 
                           p.category_id, p.status, p.image_url, p.created_at, p.updated_at,
                           c.name as category_name
                    FROM shop.products p
                    LEFT JOIN shop.categories c ON p.category_id = c.id
                    WHERE p.status = 'on_sale'
                    ORDER BY p.created_at DESC
                    LIMIT %s
                """
                
                start_time = time.time()
                cursor.execute(query, (limit,))
                rows = cursor.fetchall()
                db_time = (time.time() - start_time) * 1000
                logger.debug(f"Cache miss, DB query for {cache_key} took {db_time:.2f} ms")
                
                products = []
                for row in rows:
                    product = Product(
                        id=row[0],
                        name=row[1],
                        description=row[2],
                        price=Decimal(str(row[3])),
                        stock=row[4],
                        category_id=row[5],
                        status=row[6],
                        image_url=row[7],
                        created_at=row[8],
                        updated_at=row[9],
                        category_name=row[10]
                    )
                    products.append(product)
                
                cache_data = [p.to_dict() for p in products]
                CacheService.set_cached_data(cache_key, cache_data, ttl=300)
                
                return products
        except Exception as e:
            logger.error(f"Failed to get hot products: {str(e)}")
            raise DatabaseError("Database error when fetching hot products")

    @staticmethod
    def get_product_by_id(product_id: int, only_on_sale: bool = True) -> Optional[Product]:
        cache_key = f"product:{product_id}"
        
        cached_data = CacheService.get_cached_data(cache_key)
        if cached_data:
            return Product(
                id=cached_data['id'],
                name=cached_data['name'],
                description=cached_data['description'],
                price=Decimal(str(cached_data['price'])),
                stock=cached_data['stock'],
                category_id=cached_data['category_id'],
                status=cached_data['status'],
                image_url=cached_data.get('image_url'),  # 修复：添加 image_url 字段
                created_at=datetime.fromisoformat(cached_data['created_at']) if cached_data['created_at'] else None,
                updated_at=datetime.fromisoformat(cached_data['updated_at']) if cached_data['updated_at'] else None,
                category_name=cached_data['category_name']
            )
        
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                query = """
                    SELECT p.id, p.name, p.description, p.price, p.stock, 
                           p.category_id, p.status, p.image_url, p.created_at, p.updated_at,
                           c.name as category_name
                    FROM shop.products p
                    LEFT JOIN shop.categories c ON p.category_id = c.id
                    WHERE p.id = %s
                """
                params = [product_id]
                
                if only_on_sale:
                    query += " AND p.status = 'on_sale'"
                
                start_time = time.time()
                cursor.execute(query, params)
                row = cursor.fetchone()
                db_time = (time.time() - start_time) * 1000
                logger.debug(f"Cache miss, DB query for {cache_key} took {db_time:.2f} ms")
                
                if not row:
                    return None
                
                product = Product(
                    id=row[0],
                    name=row[1],
                    description=row[2],
                    price=Decimal(str(row[3])),
                    stock=row[4],
                    category_id=row[5],
                    status=row[6],
                    image_url=row[7],
                    created_at=row[8],
                    updated_at=row[9],
                    category_name=row[10]
                )
                
                cache_data = product.to_dict()
                CacheService.set_cached_data(cache_key, cache_data, ttl=600)
                
                return product
        except Exception as e:
            logger.error(f"Failed to get product by id {product_id}: {str(e)}")
            raise DatabaseError("Database error when fetching product")

    @staticmethod
    def invalidate_product_cache(product_id: Optional[int] = None, invalidate_hot_list: bool = False) -> None:
        """失效产品相关缓存"""
        keys_to_delete = []
        
        if product_id:
            keys_to_delete.append(f"product:{product_id}")
        
        if invalidate_hot_list:
            keys_to_delete.append("hot:products:list")
        
        if keys_to_delete:
            CacheService.delete_cached_keys(keys_to_delete)

    @staticmethod
    def create_product(
        name: str,
        description: Optional[str],
        price: Decimal,
        stock: int,
        category_id: Optional[int] = None,
        image_url: Optional[str] = None
    ) -> Product:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                if category_id:
                    cursor.execute(
                        "SELECT id FROM shop.categories WHERE id = %s",
                        (category_id,)
                    )
                    if not cursor.fetchone():
                        raise NotFoundError("Category not found")
                
                cursor.execute(
                    """
                    INSERT INTO shop.products (name, description, price, stock, category_id, image_url)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id, status, created_at, updated_at
                    """,
                    (name, description, price, stock, category_id, image_url)
                )
                row = cursor.fetchone()
                conn.commit()
                
                product = Product(
                    id=row[0],
                    name=name,
                    description=description,
                    price=price,
                    stock=stock,
                    category_id=category_id,
                    status=row[1],
                    image_url=image_url,
                    created_at=row[2],
                    updated_at=row[3]
                )
                
                if product.category_id:
                    cursor.execute(
                        "SELECT name FROM shop.categories WHERE id = %s",
                        (product.category_id,)
                    )
                    category_row = cursor.fetchone()
                    if category_row:
                        product.category_name = category_row[0]
                
                ProductService.invalidate_product_cache(invalidate_hot_list=True)
                
                return product
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to create product: {str(e)}")
            raise DatabaseError("Database error when creating product")

    @staticmethod
    def update_product(
        product_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        price: Optional[Decimal] = None,
        stock: Optional[int] = None,
        category_id: Optional[int] = None,
        image_url: Optional[str] = None
    ) -> Product:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT id FROM shop.products WHERE id = %s",
                    (product_id,)
                )
                if not cursor.fetchone():
                    raise NotFoundError("Product not found")
                
                if category_id is not None:
                    cursor.execute(
                        "SELECT id FROM shop.categories WHERE id = %s",
                        (category_id,)
                    )
                    if not cursor.fetchone() and category_id is not None:
                        raise NotFoundError("Category not found")
                
                updates = []
                params = []
                
                if name is not None:
                    updates.append("name = %s")
                    params.append(name)
                
                if description is not None:
                    updates.append("description = %s")
                    params.append(description)
                
                if price is not None:
                    updates.append("price = %s")
                    params.append(price)
                
                if stock is not None:
                    updates.append("stock = %s")
                    params.append(stock)
                
                if category_id is not None:
                    updates.append("category_id = %s")
                    params.append(category_id)
                
                if image_url is not None:
                    updates.append("image_url = %s")
                    params.append(image_url)
                
                if not updates:
                    raise BusinessError("No updates provided")
                
                updates.append("updated_at = CURRENT_TIMESTAMP")
                params.append(product_id)
                
                cursor.execute(
                    f"""
                    UPDATE shop.products SET {', '.join(updates)}
                    WHERE id = %s
                    RETURNING id, name, description, price, stock, category_id, status, image_url, created_at, updated_at
                    """,
                    params
                )
                row = cursor.fetchone()
                conn.commit()
                
                product = Product(
                    id=row[0],
                    name=row[1],
                    description=row[2],
                    price=Decimal(str(row[3])),
                    stock=row[4],
                    category_id=row[5],
                    status=row[6],
                    image_url=row[7],
                    created_at=row[8],
                    updated_at=row[9]
                )
                
                if product.category_id:
                    cursor.execute(
                        "SELECT name FROM shop.categories WHERE id = %s",
                        (product.category_id,)
                    )
                    category_row = cursor.fetchone()
                    if category_row:
                        product.category_name = category_row[0]
                
                ProductService.invalidate_product_cache(product_id=product_id, invalidate_hot_list=True)
                
                return product
        except NotFoundError:
            raise
        except BusinessError:
            raise
        except Exception as e:
            logger.error(f"Failed to update product: {str(e)}")
            raise DatabaseError("Database error when updating product")

    @staticmethod
    def update_product_status(product_id: int, status: str) -> Product:
        try:
            if status not in ['on_sale', 'off_sale']:
                raise BusinessError("Invalid status")
            
            with get_db() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT id FROM shop.products WHERE id = %s",
                    (product_id,)
                )
                if not cursor.fetchone():
                    raise NotFoundError("Product not found")
                
                cursor.execute(
                    """
                    UPDATE shop.products SET status = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                    RETURNING id, name, description, price, stock, category_id, status, image_url, created_at, updated_at
                    """,
                    (status, product_id)
                )
                row = cursor.fetchone()
                conn.commit()
                
                product = Product(
                    id=row[0],
                    name=row[1],
                    description=row[2],
                    price=Decimal(str(row[3])),
                    stock=row[4],
                    category_id=row[5],
                    status=row[6],
                    image_url=row[7],
                    created_at=row[8],
                    updated_at=row[9]
                )
                
                if product.category_id:
                    cursor.execute(
                        "SELECT name FROM shop.categories WHERE id = %s",
                        (product.category_id,)
                    )
                    category_row = cursor.fetchone()
                    if category_row:
                        product.category_name = category_row[0]
                
                ProductService.invalidate_product_cache(product_id=product_id, invalidate_hot_list=True)
                
                return product
        except NotFoundError:
            raise
        except BusinessError:
            raise
        except Exception as e:
            logger.error(f"Failed to update product status: {str(e)}")
            raise DatabaseError("Database error when updating product status")
