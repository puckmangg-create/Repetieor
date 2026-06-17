"""
Сервис для работы с пользователями.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database.models import User
import logging

logger = logging.getLogger(__name__)


async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    username: str | None,
    first_name: str | None,
) -> User:
    """Возвращает существующего пользователя или создаёт нового."""
    result = await session.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        logger.info(f"Новый пользователь: {telegram_id} (@{username})")
    return user


async def get_all_users(session: AsyncSession) -> list[User]:
    """Список всех пользователей."""
    result = await session.execute(select(User).order_by(User.created_at.desc()))
    return result.scalars().all()


async def get_users_count(session: AsyncSession) -> int:
    """Количество зарегистрированных пользователей."""
    result = await session.execute(select(func.count(User.id)))
    return result.scalar_one()
