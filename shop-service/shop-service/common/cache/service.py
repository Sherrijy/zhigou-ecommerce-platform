import json
import time
from typing import Optional, Any
from infrastructure.redis_client import get_redis
from common.logger import logger


class CacheService:
    @staticmethod
    def get_cached_data(key: str) -> Optional[Any]:
        try:
            redis_client = get_redis()
            
            start_time = time.time()
            cached_data = redis_client.get(key)
            redis_time = (time.time() - start_time) * 1000
            
            if cached_data:
                logger.debug(f"Cache hit for key: {key}, Redis query took {redis_time:.2f} ms")
                return json.loads(cached_data)
            logger.debug(f"Cache miss for key: {key}, Redis query took {redis_time:.2f} ms")
            return None
        except Exception as e:
            logger.warning(f"Failed to get cache for key {key}: {str(e)}")
            return None

    @staticmethod
    def set_cached_data(key: str, data: Any, ttl: int) -> None:
        try:
            redis_client = get_redis()
            json_data = json.dumps(data, ensure_ascii=False)
            redis_client.setex(key, ttl, json_data)
            logger.debug(f"Cache set for key: {key} with TTL: {ttl}s")
        except Exception as e:
            logger.warning(f"Failed to set cache for key {key}: {str(e)}")

    @staticmethod
    def delete_cached_data(key: str) -> None:
        try:
            redis_client = get_redis()
            redis_client.delete(key)
            logger.debug(f"Cache deleted for key: {key}")
        except Exception as e:
            logger.warning(f"Failed to delete cache for key {key}: {str(e)}")

    @staticmethod
    def delete_cached_pattern(pattern: str) -> None:
        try:
            redis_client = get_redis()
            keys = redis_client.keys(pattern)
            if keys:
                pipe = redis_client.pipeline()
                for key in keys:
                    pipe.delete(key)
                pipe.execute()
                logger.debug(f"Cache deleted for pattern: {pattern}, keys: {len(keys)}")
        except Exception as e:
            logger.warning(f"Failed to delete cache for pattern {pattern}: {str(e)}")

    @staticmethod
    def delete_cached_keys(keys: list[str]) -> None:
        """批量删除缓存，使用 Redis Pipeline 优化性能"""
        try:
            redis_client = get_redis()
            if keys:
                pipe = redis_client.pipeline()
                for key in keys:
                    pipe.delete(key)
                pipe.execute()
                logger.debug(f"Batch cache deleted for keys: {keys}")
        except Exception as e:
            logger.warning(f"Failed to batch delete cache: {str(e)}")
