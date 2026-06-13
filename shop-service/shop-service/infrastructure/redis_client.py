import os
from typing import Optional
import redis
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.logger import logger

_redis_client: Optional[redis.Redis] = None


def init_redis() -> None:
    global _redis_client
    redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
    _redis_client = redis.from_url(redis_url, decode_responses=True)
    _redis_client.ping()
    logger.info("Redis client initialized")


def get_redis() -> redis.Redis:
    if _redis_client is None:
        raise RuntimeError("Redis not initialized")
    return _redis_client


def close_redis() -> None:
    global _redis_client
    if _redis_client is not None:
        _redis_client.close()
        _redis_client = None
        logger.info("Redis client closed")
