"""
Фильтр доступа к административной панели.
"""
from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from app.config import settings


class IsAdmin(BaseFilter):
    """Разрешает доступ только администратору (ADMIN_ID из .env)."""

    async def __call__(self, event: Message | CallbackQuery) -> bool:
        user_id = event.from_user.id if event.from_user else None
        return user_id == settings.admin_id
