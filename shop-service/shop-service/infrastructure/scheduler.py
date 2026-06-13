from typing import Optional
from apscheduler.schedulers.background import BackgroundScheduler
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.logger import logger
from domain.orders.service import OrderService

_scheduler: Optional[BackgroundScheduler] = None


def init_scheduler() -> None:
    global _scheduler
    _scheduler = BackgroundScheduler()
    
    # 添加超时订单取消任务
    _scheduler.add_job(
        func=OrderService.cancel_pending_orders,
        trigger='interval',
        minutes=5,
        kwargs={'timeout_minutes': 30},
        misfire_grace_time=60,
        id='cancel_timeout_orders',
        name='Cancel timeout orders',
        replace_existing=True
    )
    
    logger.info("APScheduler initialized with timeout order cancellation job")


def get_scheduler() -> BackgroundScheduler:
    if _scheduler is None:
        raise RuntimeError("Scheduler not initialized")
    return _scheduler


def start_scheduler() -> None:
    if _scheduler is not None and not _scheduler.running:
        _scheduler.start()
        logger.info("APScheduler started")


def shutdown_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
        logger.info("APScheduler shutdown")
