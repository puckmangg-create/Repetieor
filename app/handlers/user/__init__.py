from aiogram import Router
from .start import router as start_router
from .info import router as info_router
from .application import router as application_router
from .reviews import router as reviews_router
from .materials import router as materials_router

user_router = Router()
user_router.include_routers(
    start_router,
    info_router,
    application_router,
    reviews_router,
    materials_router,
)

__all__ = ["user_router"]
