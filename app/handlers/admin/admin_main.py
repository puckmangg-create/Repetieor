"""
Административная панель: главное меню и статистика.
"""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession

from app.middlewares.admin_filter import IsAdmin
from app.keyboards.reply.admin_keyboards import admin_main_keyboard
from app.keyboards.reply.user_keyboards import main_menu_keyboard
from app.services import (
    get_users_count, get_applications_count,
    get_reviews_count, get_materials_count, get_applications_this_month,
)

router = Router()
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


@router.message(Command("admin"))
async def admin_panel(message: Message):
    """Открывает административную панель."""
    await message.answer(
        "⚙️ <b>Административная панель</b>\n\n"
        f"👋 Привет, {message.from_user.first_name}!\n"
        "Выберите раздел:",
        parse_mode="HTML",
        reply_markup=admin_main_keyboard(),
    )


@router.message(F.text == "🏠 Выйти из панели")
async def exit_admin(message: Message):
    """Возврат в обычное меню."""
    await message.answer(
        "Вы вышли из панели администратора.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(F.text == "📊 Статистика")
async def show_statistics(message: Message, session: AsyncSession):
    """Общая статистика."""
    users = await get_users_count(session)
    apps = await get_applications_count(session)
    reviews = await get_reviews_count(session)
    materials = await get_materials_count(session)
    apps_month = await get_applications_this_month(session)

    text = (
        "📊 <b>Статистика</b>\n\n"
        f"👥 Пользователей: <b>{users}</b>\n"
        f"📋 Заявок всего: <b>{apps}</b>\n"
        f"📅 Заявок за месяц: <b>{apps_month}</b>\n"
        f"⭐ Отзывов: <b>{reviews}</b>\n"
        f"📚 Материалов: <b>{materials}</b>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "⚙ Настройки")
async def settings_info(message: Message):
    """Информация о текущих настройках."""
    from app.config import settings as s
    text = (
        "⚙️ <b>Настройки</b>\n\n"
        f"Admin ID: <code>{s.admin_id}</code>\n"
        f"Цена 60 мин: {s.price_60} ₽\n"
        f"Цена 90 мин: {s.price_90} ₽\n"
        f"Антиспам: {s.spam_limit} сообщ. / {s.spam_window} сек.\n\n"
        "<i>Настройки меняются через .env файл.</i>"
    )
    await message.answer(text, parse_mode="HTML")
