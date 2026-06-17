"""
ReplyKeyboard клавиатуры для пользователей.
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="📖 О преподавателе"),
                KeyboardButton(text="💰 Стоимость занятий"),
            ],
            [
                KeyboardButton(text="📝 Записаться на урок"),
                KeyboardButton(text="📚 Учебные материалы"),
            ],
            [
                KeyboardButton(text="⭐ Отзывы"),
                KeyboardButton(text="📞 Связаться"),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите раздел...",
    )


def subject_keyboard() -> ReplyKeyboardMarkup:
    """Выбор предмета при записи."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Физика"), KeyboardButton(text="Математика")],
            [KeyboardButton(text="Оба предмета")],
            [KeyboardButton(text="❌ Отмена")],
        ],
        resize_keyboard=True,
    )


def confirm_keyboard() -> ReplyKeyboardMarkup:
    """Подтверждение заявки."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Подтвердить"), KeyboardButton(text="✏️ Изменить")],
            [KeyboardButton(text="❌ Отмена")],
        ],
        resize_keyboard=True,
    )


def cancel_keyboard() -> ReplyKeyboardMarkup:
    """Кнопка отмены."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True,
    )


def materials_category_keyboard() -> ReplyKeyboardMarkup:
    """Категории учебных материалов."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⚛️ Физика"), KeyboardButton(text="📐 Математика")],
            [KeyboardButton(text="📊 ЕГЭ"), KeyboardButton(text="📋 ОГЭ")],
            [KeyboardButton(text="🎓 Студентам")],
            [KeyboardButton(text="🏠 Главное меню")],
        ],
        resize_keyboard=True,
    )
