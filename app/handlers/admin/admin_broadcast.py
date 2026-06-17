"""
Административный раздел: рассылка всем пользователям.
"""
import asyncio
from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.middlewares.admin_filter import IsAdmin
from app.keyboards.reply.admin_keyboards import admin_main_keyboard, admin_cancel_keyboard
from app.states import BroadcastStates
from app.services import get_all_users
import logging

logger = logging.getLogger(__name__)
router = Router()
router.message.filter(IsAdmin())


@router.message(F.text == "📢 Рассылка")
async def start_broadcast(message: Message, state: FSMContext):
    """Начало рассылки."""
    await state.set_state(BroadcastStates.message)
    await message.answer(
        "📢 <b>Рассылка</b>\n\n"
        "Отправьте сообщение для рассылки.\n"
        "Поддерживается: текст, фото, документы.\n\n"
        "⚠️ Сообщение будет отправлено ВСЕМ пользователям!",
        parse_mode="HTML",
        reply_markup=admin_cancel_keyboard(),
    )


@router.message(F.text == "❌ Отмена", BroadcastStates)
async def cancel_broadcast(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Рассылка отменена.", reply_markup=admin_main_keyboard())


@router.message(BroadcastStates.message)
async def process_broadcast(message: Message, state: FSMContext, session: AsyncSession, bot: Bot):
    """Выполняет рассылку."""
    await state.clear()
    users = await get_all_users(session)

    if not users:
        await message.answer("😕 Нет пользователей для рассылки.")
        return

    await message.answer(
        f"📤 Начинаю рассылку для <b>{len(users)}</b> пользователей...",
        parse_mode="HTML",
        reply_markup=admin_main_keyboard(),
    )

    success = 0
    failed = 0

    for user in users:
        try:
            # Пересылаем оригинальное сообщение (с фото/документом если есть)
            await message.copy_to(chat_id=user.telegram_id)
            success += 1
        except Exception as e:
            logger.warning(f"Ошибка рассылки для {user.telegram_id}: {e}")
            failed += 1

        # Задержка чтобы не получить flood-ban от Telegram
        await asyncio.sleep(0.05)

    await message.answer(
        f"✅ <b>Рассылка завершена!</b>\n\n"
        f"📨 Отправлено: {success}\n"
        f"❌ Ошибок: {failed}",
        parse_mode="HTML",
    )
