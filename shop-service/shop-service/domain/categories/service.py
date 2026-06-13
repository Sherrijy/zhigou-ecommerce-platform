import time
from typing import List, Optional
from datetime import datetime
from infrastructure.database import get_db
from common.exceptions import DatabaseError, NotFoundError, BusinessError
from common.logger import logger
from common.cache import CacheService
from .models import Category


class CategoryService:
    @staticmethod
    def get_all_categories() -> List[Category]:
        cache_key = "categories:tree"
        
        cached_data = CacheService.get_cached_data(cache_key)
        if cached_data:
            def dict_to_category(data: dict) -> Category:
                category = Category(
                    id=data['id'],
                    name=data['name'],
                    parent_id=data['parent_id'],
                    created_at=datetime.fromisoformat(data['created_at']) if data['created_at'] else None,
                    updated_at=datetime.fromisoformat(data['updated_at']) if data['updated_at'] else None
                )
                for child_data in data.get('children', []):
                    category.children.append(dict_to_category(child_data))
                return category
            
            return [dict_to_category(cat_data) for cat_data in cached_data]
        
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                start_time = time.time()
                cursor.execute(
                    "SELECT id, name, parent_id, created_at, updated_at FROM shop.categories ORDER BY id"
                )
                rows = cursor.fetchall()
                db_time = (time.time() - start_time) * 1000
                logger.debug(f"Cache miss, DB query for {cache_key} took {db_time:.2f} ms")
                
                categories: List[Category] = []
                category_map = {}
                
                for row in rows:
                    category = Category(
                        id=row[0],
                        name=row[1],
                        parent_id=row[2],
                        created_at=row[3],
                        updated_at=row[4]
                    )
                    categories.append(category)
                    category_map[category.id] = category
                
                for category in categories:
                    if category.parent_id and category.parent_id in category_map:
                        category_map[category.parent_id].children.append(category)
                
                result = [cat for cat in categories if cat.parent_id is None]
                
                cache_data = [cat.to_dict(include_children=True) for cat in result]
                CacheService.set_cached_data(cache_key, cache_data, ttl=1800)
                
                return result
        except Exception as e:
            logger.error(f"Failed to get categories: {str(e)}")
            raise DatabaseError("Database error when fetching categories")

    @staticmethod
    def invalidate_category_cache() -> None:
        """失效分类相关缓存"""
        CacheService.delete_cached_data("categories:tree")

    @staticmethod
    def get_all_categories_flat() -> List[Category]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, name, parent_id, created_at, updated_at FROM shop.categories ORDER BY id"
                )
                rows = cursor.fetchall()
                
                categories: List[Category] = []
                
                for row in rows:
                    category = Category(
                        id=row[0],
                        name=row[1],
                        parent_id=row[2],
                        created_at=row[3],
                        updated_at=row[4]
                    )
                    categories.append(category)
                
                return categories
        except Exception as e:
            logger.error(f"Failed to get categories: {str(e)}")
            raise DatabaseError("Database error when fetching categories")

    @staticmethod
    def get_category_by_id(category_id: int) -> Optional[Category]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, name, parent_id, created_at, updated_at FROM shop.categories WHERE id = %s",
                    (category_id,)
                )
                row = cursor.fetchone()
                
                if not row:
                    return None
                
                return Category(
                    id=row[0],
                    name=row[1],
                    parent_id=row[2],
                    created_at=row[3],
                    updated_at=row[4]
                )
        except Exception as e:
            logger.error(f"Failed to get category by id: {str(e)}")
            raise DatabaseError("Database error when fetching category")

    @staticmethod
    def create_category(name: str, parent_id: Optional[int] = None) -> Category:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                if parent_id:
                    cursor.execute(
                        "SELECT id FROM shop.categories WHERE id = %s",
                        (parent_id,)
                    )
                    if not cursor.fetchone():
                        raise NotFoundError("Parent category not found")
                
                cursor.execute(
                    "INSERT INTO shop.categories (name, parent_id) VALUES (%s, %s) RETURNING id, created_at, updated_at",
                    (name, parent_id)
                )
                row = cursor.fetchone()
                conn.commit()
                
                CategoryService.invalidate_category_cache()
                
                return Category(
                    id=row[0],
                    name=name,
                    parent_id=parent_id,
                    created_at=row[1],
                    updated_at=row[2]
                )
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to create category: {str(e)}")
            raise DatabaseError("Database error when creating category")

    @staticmethod
    def update_category(category_id: int, name: Optional[str] = None, parent_id: Optional[int] = None) -> Category:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT id, name, parent_id FROM shop.categories WHERE id = %s",
                    (category_id,)
                )
                if not cursor.fetchone():
                    raise NotFoundError("Category not found")
                
                if parent_id and parent_id != category_id:
                    cursor.execute(
                        "SELECT id FROM shop.categories WHERE id = %s",
                        (parent_id,)
                    )
                    if not cursor.fetchone():
                        raise NotFoundError("Parent category not found")
                
                if parent_id == category_id:
                    raise BusinessError("Cannot set parent to self")
                
                updates = []
                params = []
                
                if name is not None:
                    updates.append("name = %s")
                    params.append(name)
                
                if parent_id is not None:
                    updates.append("parent_id = %s")
                    params.append(parent_id)
                
                if not updates:
                    raise BusinessError("No updates provided")
                
                updates.append("updated_at = CURRENT_TIMESTAMP")
                params.append(category_id)
                
                cursor.execute(
                    f"UPDATE categories SET {', '.join(updates)} WHERE id = %s RETURNING id, name, parent_id, created_at, updated_at",
                    params
                )
                row = cursor.fetchone()
                conn.commit()
                
                CategoryService.invalidate_category_cache()
                
                return Category(
                    id=row[0],
                    name=row[1],
                    parent_id=row[2],
                    created_at=row[3],
                    updated_at=row[4]
                )
        except NotFoundError:
            raise
        except BusinessError:
            raise
        except Exception as e:
            logger.error(f"Failed to update category: {str(e)}")
            raise DatabaseError("Database error when updating category")

    @staticmethod
    def delete_category(category_id: int):
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT id FROM shop.categories WHERE id = %s",
                    (category_id,)
                )
                if not cursor.fetchone():
                    raise NotFoundError("Category not found")
                
                cursor.execute(
                    "SELECT id FROM shop.products WHERE category_id = %s",
                    (category_id,)
                )
                if cursor.fetchone():
                    raise BusinessError("Cannot delete category with existing products")
                
                cursor.execute("UPDATE categories SET parent_id = NULL WHERE parent_id = %s", (category_id,))
                
                cursor.execute("DELETE FROM shop.categories WHERE id = %s", (category_id,))
                conn.commit()
                
                CategoryService.invalidate_category_cache()
        except NotFoundError:
            raise
        except BusinessError:
            raise
        except Exception as e:
            logger.error(f"Failed to delete category: {str(e)}")
            raise DatabaseError("Database error when deleting category")

    @staticmethod
    def get_category_and_subcategory_ids(category_id: int) -> List[int]:
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                
                category_ids = [category_id]
                
                cursor.execute(
                    "SELECT id FROM shop.categories WHERE parent_id = %s",
                    (category_id,)
                )
                subcategories = cursor.fetchall()
                
                for sub in subcategories:
                    category_ids.append(sub[0])
                
                return category_ids
        except Exception as e:
            logger.error(f"Failed to get category and subcategory ids: {str(e)}")
            raise DatabaseError("Database error when fetching category ids")
