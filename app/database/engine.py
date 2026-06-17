"""
Инициализация базы данных.
Поддерживает SQLite (по умолчанию) и PostgreSQL.
"""
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.database.models import Base
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Создаём директорию data/ для SQLite файла
os.makedirs("data", exist_ok=True)

engine = create_async_engine(
    settings.database_url,
    echo=False,           # Установить True для отладки SQL-запросов
    pool_pre_ping=True,   # Проверка соединения перед использованием
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db() -> None:
    """Создаёт все таблицы при первом запуске."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("База данных инициализирована")


async def get_session() -> AsyncSession:
    """Генератор сессий для зависимостей."""
    async with AsyncSessionLocal() as session:
        yield session
