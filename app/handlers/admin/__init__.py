from aiogram import Router
from .admin_main import router as admin_main_router
from .admin_applications import router as admin_applications_router
from .admin_users import router as admin_users_router
from .admin_materials import router as admin_materials_router
from .admin_reviews import router as admin_reviews_router
from .admin_broadcast import router as admin_broadcast_router

admin_router = Router()
admin_router.include_routers(
    admin_main_router,
    admin_applications_router,
    admin_users_router,
    admin_materials_router,
    admin_reviews_router,
    admin_broadcast_router,
)

__all__ = ["admin_router"]
