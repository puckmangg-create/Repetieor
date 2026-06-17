"""
InlineKeyboard клавиатуры.
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def application_actions_keyboard(app_id: int) -> InlineKeyboardMarkup:
    """Кнопки действий над заявкой."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Принять", callback_data=f"app:accept:{app_id}"),
        InlineKeyboardButton(text="🏁 Завершить", callback_data=f"app:complete:{app_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="❌ Отклонить", callback_data=f"app:reject:{app_id}"),
    )
    return builder.as_markup()


def applications_filter_keyboard() -> InlineKeyboardMarkup:
    """Фильтры заявок."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🆕 Новые", callback_data="apps_filter:new"),
        InlineKeyboardButton(text="🔄 В работе", callback_data="apps_filter:in_progress"),
    )
    builder.row(
        InlineKeyboardButton(text="✅ Завершённые", callback_data="apps_filter:completed"),
        InlineKeyboardButton(text="❌ Отклонённые", callback_data="apps_filter:rejected"),
    )
    builder.row(
        InlineKeyboardButton(text="📋 Все", callback_data="apps_filter:all"),
    )
    return builder.as_markup()


def reviews_pagination_keyboard(page: int, total_pages: int) -> InlineKeyboardMarkup:
    """Пагинация для отзывов."""
    builder = InlineKeyboardBuilder()
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️ Назад", callback_data=f"reviews_page:{page - 1}")
        )
    nav_buttons.append(
        InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="noop")
    )
    if page < total_pages - 1:
        nav_buttons.append(
            InlineKeyboardButton(text="Вперёд ▶️", callback_data=f"reviews_page:{page + 1}")
        )
    builder.row(*nav_buttons)
    builder.row(
        InlineKeyboardButton(text="✍️ Оставить отзыв", callback_data="leave_review")
    )
    return builder.as_markup()


def materials_pagination_keyboard(
    page: int, total_pages: int, category: str
) -> InlineKeyboardMarkup:
    """Пагинация для материалов."""
    builder = InlineKeyboardBuilder()
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="◀️", callback_data=f"mat_page:{category}:{page - 1}"
            )
        )
    nav_buttons.append(
        InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="noop")
    )
    if page < total_pages - 1:
        nav_buttons.append(
            InlineKeyboardButton(
                text="▶️", callback_data=f"mat_page:{category}:{page + 1}"
            )
        )
    builder.row(*nav_buttons)
    return builder.as_markup()


def delete_review_keyboard(review_id: int) -> InlineKeyboardMarkup:
    """Удаление отзыва (для администратора)."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🗑 Удалить", callback_data=f"del_review:{review_id}"
        )
    )
    return builder.as_markup()


def delete_material_keyboard(material_id: int) -> InlineKeyboardMarkup:
    """Удаление материала (для администратора)."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🗑 Удалить", callback_data=f"del_material:{material_id}"
        )
    )
    return builder.as_markup()
