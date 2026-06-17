"""
Точка входа: инициализация бота и запуск polling.
"""
import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from app.config import settings
from app.database import init_db
from app.handlers import user_router, admin_router
from app.middlewares import DatabaseMiddleware, AntiSpamMiddleware

# ── Настройка логирования ──────────────────────────────────────────────────
Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


async def main() -> None:
    logger.info("Запуск бота...")

    # Инициализируем базу данных
    await init_db()

   # Создаём бота и диспетчера
    from aiogram.client.default import DefaultBotProperties
    bot = Bot(token=settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    # Подключаем middleware
    dp.message.middleware(DatabaseMiddleware())
    dp.callback_query.middleware(DatabaseMiddleware())
    dp.message.middleware(AntiSpamMiddleware())

    # Регистрируем роутеры:
    # admin_router — первым, чтобы его фильтры сработали раньше
    dp.include_router(admin_router)
    dp.include_router(user_router)

    logger.info("Бот запущен. Начинаю polling...")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()
        logger.info("Бот остановлен.")


if __name__ == "__main__":
    asyncio.run(main())
