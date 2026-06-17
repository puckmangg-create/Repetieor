"""
Административный раздел: управление заявками.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from app.middlewares.admin_filter import IsAdmin
from app.keyboards.inline import application_actions_keyboard, applications_filter_keyboard
from app.services import get_applications, update_application_status
from app.database.models import ApplicationStatus
from app.utils import format_application

router = Router()
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())

STATUS_MAP = {
    "new": ApplicationStatus.new,
    "in_progress": ApplicationStatus.in_progress,
    "completed": ApplicationStatus.completed,
    "rejected": ApplicationStatus.rejected,
    "all": None,
}


@router.message(F.text == "📋 Заявки")
async def show_applications_menu(message: Message):
    """Меню фильтров заявок."""
    await message.answer(
        "📋 <b>Заявки</b>\n\nВыберите фильтр:",
        parse_mode="HTML",
        reply_markup=applications_filter_keyboard(),
    )


@router.callback_query(F.data.startswith("apps_filter:"))
async def filter_applications(callback: CallbackQuery, session: AsyncSession):
    """Показывает заявки с фильтром."""
    filter_key = callback.data.split(":")[1]
    status = STATUS_MAP.get(filter_key)
    applications = await get_applications(session, status=status)

    if not applications:
        await callback.message.answer("😕 Заявок не найдено.")
        await callback.answer()
        return

    await callback.message.answer(
        f"📋 Найдено заявок: <b>{len(applications)}</b>",
        parse_mode="HTML",
    )
    for app in applications:
        text = format_application(app)
        await callback.message.answer(
            text,
            parse_mode="HTML",
            reply_markup=application_actions_keyboard(app.id),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("app:"))
async def process_application_action(callback: CallbackQuery, session: AsyncSession):
    """Изменение статуса заявки."""
    _, action, app_id_str = callback.data.split(":")
    app_id = int(app_id_str)

    action_to_status = {
        "accept": ApplicationStatus.in_progress,
        "complete": ApplicationStatus.completed,
        "reject": ApplicationStatus.rejected,
    }
    new_status = action_to_status.get(action)
    if not new_status:
        await callback.answer("Неизвестное действие.")
        return

    app = await update_application_status(session, app_id, new_status)
    if app:
        label = {
            ApplicationStatus.in_progress: "🔄 В работе",
            ApplicationStatus.completed: "✅ Завершена",
            ApplicationStatus.rejected: "❌ Отклонена",
        }.get(new_status, "Обновлено")
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.answer(f"Статус изменён: {label}", show_alert=True)
    else:
        await callback.answer("Заявка не найдена.", show_alert=True)
