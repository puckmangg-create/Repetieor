"""
Административный раздел: просмотр пользователей.
"""
from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.middlewares.admin_filter import IsAdmin
from app.services import get_all_users

router = Router()
router.message.filter(IsAdmin())


@router.message(F.text == "👥 Пользователи")
async def show_users(message: Message, session: AsyncSession):
    """Список пользователей."""
    users = await get_all_users(session)
    if not users:
        await message.answer("😕 Пользователей пока нет.")
        return

    await message.answer(f"👥 <b>Пользователи</b> ({len(users)}):", parse_mode="HTML")

    # Отправляем пачками по 20 чтобы не превысить лимит
    chunk = []
    for u in users:
        username = f"@{u.username}" if u.username else "—"
        name = u.first_name or "—"
        date = u.created_at.strftime("%d.%m.%Y")
        chunk.append(
            f"🆔 <code>{u.telegram_id}</code> | {name} | {username} | {date}"
        )
        if len(chunk) == 20:
            await message.answer("\n".join(chunk), parse_mode="HTML")
            chunk = []

    if chunk:
        await message.answer("\n".join(chunk), parse_mode="HTML")
