"""
Сервис для работы с заявками на уроки.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.database.models import Application, ApplicationStatus, User
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


async def create_application(session: AsyncSession, user_id: int, data: dict) -> Application:
    """Создаёт новую заявку."""
    app = Application(
        user_id=user_id,
        name=data["name"],
        age=data["age"],
        subject=data["subject"],
        grade=data["grade"],
        goal=data["goal"],
        available_time=data["available_time"],
        contact=data["contact"],
    )
    session.add(app)
    await session.commit()
    await session.refresh(app)
    logger.info(f"Новая заявка #{app.id} от пользователя {user_id}")
    return app


async def get_applications(
    session: AsyncSession,
    status: ApplicationStatus | None = None,
) -> list[Application]:
    """Список заявок с возможной фильтрацией по статусу."""
    query = select(Application).options(selectinload(Application.user))
    if status:
        query = query.where(Application.status == status)
    query = query.order_by(Application.created_at.desc())
    result = await session.execute(query)
    return result.scalars().all()


async def update_application_status(
    session: AsyncSession, app_id: int, status: ApplicationStatus
) -> Application | None:
    """Обновляет статус заявки."""
    result = await session.execute(
        select(Application).where(Application.id == app_id)
    )
    app = result.scalar_one_or_none()
    if app:
        app.status = status
        await session.commit()
    return app


async def get_applications_count(session: AsyncSession) -> int:
    """Общее количество заявок."""
    result = await session.execute(select(func.count(Application.id)))
    return result.scalar_one()


async def get_applications_this_month(session: AsyncSession) -> int:
    """Количество заявок за текущий месяц."""
    start_of_month = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0)
    result = await session.execute(
        select(func.count(Application.id)).where(
            Application.created_at >= start_of_month
        )
    )
    return result.scalar_one()
