"""
Сервис для работы с учебными материалами.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete as sa_delete
from app.database.models import Material
import logging

logger = logging.getLogger(__name__)

MATERIALS_PER_PAGE = 5

CATEGORY_MAP = {
    "⚛️ Физика": "Физика",
    "📐 Математика": "Математика",
    "📊 ЕГЭ": "ЕГЭ",
    "📋 ОГЭ": "ОГЭ",
    "🎓 Студентам": "Студентам",
    "Физика": "Физика",
    "Математика": "Математика",
    "ЕГЭ": "ЕГЭ",
    "ОГЭ": "ОГЭ",
    "Студентам": "Студентам",
}


async def add_material(
    session: AsyncSession,
    title: str,
    category: str,
    file_id: str,
    file_type: str,
) -> Material:
    """Добавляет новый учебный материал."""
    material = Material(
        title=title,
        category=CATEGORY_MAP.get(category, category),
        file_id=file_id,
        file_type=file_type,
    )
    session.add(material)
    await session.commit()
    await session.refresh(material)
    logger.info(f"Добавлен материал '{title}' в категорию '{category}'")
    return material


async def get_materials_by_category(
    session: AsyncSession, category: str, page: int = 0
) -> tuple[list[Material], int]:
    """Возвращает материалы по категории с пагинацией."""
    clean_category = CATEGORY_MAP.get(category, category)

    total_result = await session.execute(
        select(func.count(Material.id)).where(Material.category == clean_category)
    )
    total = total_result.scalar_one()
    total_pages = max(1, (total + MATERIALS_PER_PAGE - 1) // MATERIALS_PER_PAGE)

    result = await session.execute(
        select(Material)
        .where(Material.category == clean_category)
        .order_by(Material.created_at.desc())
        .offset(page * MATERIALS_PER_PAGE)
        .limit(MATERIALS_PER_PAGE)
    )
    return result.scalars().all(), total_pages


async def get_all_materials(session: AsyncSession) -> list[Material]:
    """Все материалы (для администратора)."""
    result = await session.execute(
        select(Material).order_by(Material.created_at.desc())
    )
    return result.scalars().all()


async def delete_material(session: AsyncSession, material_id: int) -> bool:
    """Удаляет материал по ID."""
    result = await session.execute(
        select(Material).where(Material.id == material_id)
    )
    material = result.scalar_one_or_none()
    if material:
        await session.delete(material)
        await session.commit()
        return True
    return False


async def get_materials_count(session: AsyncSession) -> int:
    """Количество материалов."""
    result = await session.execute(select(func.count(Material.id)))
    return result.scalar_one()
