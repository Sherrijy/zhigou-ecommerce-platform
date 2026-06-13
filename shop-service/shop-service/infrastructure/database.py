import os
from typing import Optional
from contextlib import contextmanager
from urllib.parse import urlparse
import psycopg2
from psycopg2 import pool
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.logger import logger
from common.exceptions import DatabaseError

_db_pool: Optional[pool.ThreadedConnectionPool] = None


def init_db_pool() -> None:
    global _db_pool
    database_url = os.getenv("DATABASE_URL", "postgresql://user:1234@postgres:5432/agent")
    
    parsed = urlparse(database_url)
    
    conn_kwargs = {
        "dbname": parsed.path[1:],
        "user": parsed.username,
        "password": parsed.password,
        "host": parsed.hostname,
        "port": parsed.port or 5432,
        "options": "-c search_path=shop"  # 直接在连接参数里设置 search_path
    }
    
    _db_pool = pool.ThreadedConnectionPool(
        minconn=2, maxconn=10, **conn_kwargs)
    
    logger.info("Database connection pool initialized")


def get_db_pool() -> psycopg2.extensions.connection:
    if _db_pool is None:
        raise DatabaseError("Database pool not initialized")
    return _db_pool.getconn()


def put_db(conn: psycopg2.extensions.connection) -> None:
    if _db_pool is not None:
        _db_pool.putconn(conn)


def close_db_pool() -> None:
    global _db_pool
    if _db_pool is not None:
        _db_pool.closeall()
        _db_pool = None
        logger.info("Database connection pool closed")


@contextmanager
def get_db():
    conn = None
    try:
        conn = get_db_pool()
        yield conn
        conn.commit()
    except:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if conn is not None:
            put_db(conn)
