from fastapi import APIRouter
from .categories.routes import router as categories_router
from .products.routes import router as products_router
from .orders.routes import router as orders_router

router = APIRouter(prefix="/api/shop/admin", tags=["管理端接口"])

router.include_router(categories_router)
router.include_router(products_router)
router.include_router(orders_router)
