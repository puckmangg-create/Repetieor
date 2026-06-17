"""
Middlewares:
- DatabaseMiddleware: добавляет сессию БД в данные хэндлера
- AntiSpamMiddleware: блокирует частые сообщения
"""
import time
from collections import defaultdict
from typing import Callable, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message

from app.database.engine import AsyncSessionLocal
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class DatabaseMiddleware(BaseMiddleware):
    """
    Открывает сессию SQLAlchemy для каждого входящего апдейта
    и закрывает её после обработки.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        async with AsyncSessionLocal() as session:
            data["session"] = session
            return await handler(event, data)


class AntiSpamMiddleware(BaseMiddleware):
    """
    Ограничивает количество сообщений от одного пользователя:
    не более spam_limit сообщений за spam_window секунд.
    """

    def __init__(self):
        self.user_timestamps: dict[int, list[float]] = defaultdict(list)

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message):
            return await handler(event, data)

        user_id = event.from_user.id
        now = time.time()
        window = settings.spam_window
        limit = settings.spam_limit

        # Убираем старые записи за пределами окна
        self.user_timestamps[user_id] = [
            ts for ts in self.user_timestamps[user_id] if now - ts < window
        ]

        if len(self.user_timestamps[user_id]) >= limit:
            logger.warning(f"Спам от пользователя {user_id}")
            await event.answer(
                "⚠️ Слишком много сообщений! Подождите немного и попробуйте снова."
            )
            return  # Не передаём в хэндлер

        self.user_timestamps[user_id].append(now)
        return await handler(event, data)
