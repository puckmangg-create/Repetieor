"""
Административный раздел: управление отзывами.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from app.middlewares.admin_filter import IsAdmin
from app.keyboards.inline import delete_review_keyboard
from app.services import get_all_reviews, delete_review

router = Router()
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


@router.message(F.text == "⭐ Отзывы")
async def admin_show_reviews(message: Message, session: AsyncSession):
    """Просмотр и удаление отзывов."""
    reviews = await get_all_reviews(session)
    if not reviews:
        await message.answer("😕 Отзывов пока нет.")
        return

    await message.answer(f"⭐ Всего отзывов: <b>{len(reviews)}</b>", parse_mode="HTML")
    for r in reviews:
        name = r.user.first_name or "Аноним"
        username = f"@{r.user.username}" if r.user.username else ""
        date = r.created_at.strftime("%d.%m.%Y")
        text = (
            f"👤 {name} {username}\n"
            f"📅 {date}\n\n"
            f"{r.text}"
        )
        await message.answer(
            text,
            reply_markup=delete_review_keyboard(r.id),
        )


@router.callback_query(F.data.startswith("del_review:"))
async def handle_delete_review(callback: CallbackQuery, session: AsyncSession):
    """Удаление отзыва."""
    review_id = int(callback.data.split(":")[1])
    deleted = await delete_review(session, review_id)
    if deleted:
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.message.edit_text(callback.message.text + "\n\n🗑 <i>Удалён</i>", parse_mode="HTML")
        await callback.answer("Отзыв удалён.")
    else:
        await callback.answer("Отзыв не найден.", show_alert=True)
