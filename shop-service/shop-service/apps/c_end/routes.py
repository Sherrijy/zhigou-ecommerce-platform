from fastapi import APIRouter
from .categories.routes import router as categories_router
from .products.routes import router as products_router
from .cart.routes import router as cart_router
from .orders.routes import router as orders_router
from .logistics.routes import router as logistics_router
from .after_sales.routes import router as after_sales_router

router = APIRouter(prefix="/api/shop", tags=["C端接口"])

router.include_router(categories_router)
router.include_router(products_router)
router.include_router(cart_router)
router.include_router(orders_router)
router.include_router(logistics_router)
router.include_router(after_sales_router)
