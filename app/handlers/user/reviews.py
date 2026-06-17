"""
Обработчики раздела «Отзывы» для пользователей.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.states import ReviewStates
from app.keyboards.reply import main_menu_keyboard, cancel_keyboard
from app.keyboards.inline import reviews_pagination_keyboard
from app.services import create_review, get_reviews_page, get_or_create_user

router = Router()


def format_reviews_text(reviews, page: int, total_pages: int) -> str:
    """Форматирует список отзывов для вывода."""
    if not reviews:
        return "😕 Отзывов пока нет. Будьте первым!"

    lines = [f"⭐ <b>Отзывы учеников</b> (страница {page + 1}/{total_pages})\n"]
    for r in reviews:
        name = r.user.first_name or "Анонимно"
        date = r.created_at.strftime("%d.%m.%Y")
        lines.append(f"👤 <b>{name}</b> | {date}\n{r.text}\n")
    return "\n".join(lines)


@router.message(F.text == "⭐ Отзывы")
async def show_reviews(message: Message, session: AsyncSession):
    """Показывает первую страницу отзывов."""
    reviews, total_pages = await get_reviews_page(session, page=0)
    text = format_reviews_text(reviews, 0, total_pages)
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=reviews_pagination_keyboard(0, total_pages),
    )


@router.callback_query(F.data.startswith("reviews_page:"))
async def paginate_reviews(callback: CallbackQuery, session: AsyncSession):
    """Переключение страниц отзывов."""
    page = int(callback.data.split(":")[1])
    reviews, total_pages = await get_reviews_page(session, page=page)
    text = format_reviews_text(reviews, page, total_pages)
    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=reviews_pagination_keyboard(page, total_pages),
    )
    await callback.answer()


@router.callback_query(F.data == "leave_review")
async def start_review(callback: CallbackQuery, state: FSMContext):
    """Начало написания отзыва."""
    await state.set_state(ReviewStates.text)
    await callback.message.answer(
        "✍️ Напишите ваш отзыв:",
        reply_markup=cancel_keyboard(),
    )
    await callback.answer()


@router.message(F.text == "❌ Отмена", ReviewStates)
async def cancel_review(message: Message, state: FSMContext):
    """Отмена написания отзыва."""
    await state.clear()
    await message.answer("Отменено.", reply_markup=main_menu_keyboard())


@router.message(ReviewStates.text)
async def save_review(message: Message, state: FSMContext, session: AsyncSession):
    """Сохранение отзыва."""
    if not message.text or len(message.text.strip()) < 5:
        await message.answer("⚠️ Отзыв слишком короткий. Напишите несколько слов.")
        return

    user = await get_or_create_user(
        session,
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
    )
    await create_review(session, user.id, message.text.strip())
    await state.clear()
    await message.answer(
        "🙏 Спасибо за ваш отзыв! Он поможет другим ученикам.",
        reply_markup=main_menu_keyboard(),
    )


@router.callback_query(F.data == "noop")
async def noop_callback(callback: CallbackQuery):
    """Заглушка для неактивных кнопок (номер страницы)."""
    await callback.answer()
