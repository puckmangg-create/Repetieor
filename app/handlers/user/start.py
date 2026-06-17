"""
Обработчики стартового экрана и главного меню.
"""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart
from sqlalchemy.ext.asyncio import AsyncSession

from app.keyboards.reply import main_menu_keyboard
from app.services import get_or_create_user

router = Router()

WELCOME_TEXT = (
    "👋 <b>Добро пожаловать!</b>\n\n"
    "Я — бот-помощник репетитора по <b>физике</b> и <b>математике</b> "
    "Константина Иванова.\n\n"
    "🎯 Здесь вы можете:\n"
    "• Узнать об условиях обучения\n"
    "• Записаться на <b>бесплатный пробный урок</b>\n"
    "• Скачать учебные материалы\n"
    "• Оформить подписку на отдельное обучение с подробными видео материалами по любой теме\n"
    "• Почитать отзывы учеников\n"
    "• Связаться с репетитором напрямую\n\n"
    "Выберите раздел в меню ниже 👇"
)


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession):
    """Стартовый экран. Регистрирует пользователя при первом визите."""
    await get_or_create_user(
        session,
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
    )
    await message.answer(
        WELCOME_TEXT,
        reply_markup=main_menu_keyboard(),
        parse_mode="HTML",
    )


@router.message(F.text == "🏠 Главное меню")
async def back_to_main_menu(message: Message):
    """Возврат в главное меню."""
    await message.answer(
        "🏠 Главное меню",
        reply_markup=main_menu_keyboard(),
    )
