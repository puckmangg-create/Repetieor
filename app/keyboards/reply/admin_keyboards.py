"""
ReplyKeyboard клавиатуры для администратора.
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def admin_main_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню администратора."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Заявки"), KeyboardButton(text="👥 Пользователи")],
            [KeyboardButton(text="📚 Материалы"), KeyboardButton(text="⭐ Отзывы")],
            [KeyboardButton(text="📢 Рассылка"), KeyboardButton(text="📊 Статистика")],
            [KeyboardButton(text="⚙ Настройки"), KeyboardButton(text="🏠 Выйти из панели")],
        ],
        resize_keyboard=True,
    )


def admin_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Кнопка отмены для администратора."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True,
    )


def material_category_admin_keyboard() -> ReplyKeyboardMarkup:
    """Выбор категории при добавлении материала."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Физика"), KeyboardButton(text="Математика")],
            [KeyboardButton(text="ЕГЭ"), KeyboardButton(text="ОГЭ")],
            [KeyboardButton(text="Студентам")],
            [KeyboardButton(text="❌ Отмена")],
        ],
        resize_keyboard=True,
    )
