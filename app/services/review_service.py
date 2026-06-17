"""
Сервис для работы с отзывами.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy.orm import selectinload
from app.database.models import Review
import logging

logger = logging.getLogger(__name__)

REVIEWS_PER_PAGE = 5


async def create_review(session: AsyncSession, user_id: int, text: str) -> Review:
    """Добавляет новый отзыв."""
    review = Review(user_id=user_id, text=text)
    session.add(review)
    await session.commit()
    await session.refresh(review)
    return review


async def get_reviews_page(
    session: AsyncSession, page: int = 0
) -> tuple[list[Review], int]:
    """
    Возвращает страницу отзывов (последние 10) и общее количество страниц.
    """
    total_result = await session.execute(select(func.count(Review.id)))
    total = total_result.scalar_one()
    total_pages = max(1, (total + REVIEWS_PER_PAGE - 1) // REVIEWS_PER_PAGE)

    result = await session.execute(
        select(Review)
        .options(selectinload(Review.user))
        .order_by(Review.created_at.desc())
        .offset(page * REVIEWS_PER_PAGE)
        .limit(REVIEWS_PER_PAGE)
    )
    reviews = result.scalars().all()
    return reviews, total_pages


async def get_all_reviews(session: AsyncSession) -> list[Review]:
    """Все отзывы (для администратора)."""
    result = await session.execute(
        select(Review)
        .options(selectinload(Review.user))
        .order_by(Review.created_at.desc())
    )
    return result.scalars().all()


async def delete_review(session: AsyncSession, review_id: int) -> bool:
    """Удаляет отзыв по ID."""
    result = await session.execute(
        select(Review).where(Review.id == review_id)
    )
    review = result.scalar_one_or_none()
    if review:
        await session.delete(review)
        await session.commit()
        return True
    return False


async def get_reviews_count(session: AsyncSession) -> int:
    """Количество отзывов."""
    result = await session.execute(select(func.count(Review.id)))
    return result.scalar_one()
