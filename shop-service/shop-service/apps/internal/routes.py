
from fastapi import APIRouter
from apps.internal.orders.routes import router as orders_router
from apps.internal.logistics.routes import router as logistics_router
from apps.internal.after_sales.routes import router as after_sales_router
from apps.internal.products.routes import router as products_router
from apps.internal.users.routes import router as users_router

router = APIRouter(prefix="/api/shop/internal", tags=["内部接口"])

router.include_router(orders_router)
router.include_router(logistics_router)
router.include_router(after_sales_router)
router.include_router(products_router)
router.include_router(users_router)
