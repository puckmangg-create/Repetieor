"""
FSM-обработчик записи на урок (8 шагов).
"""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.states import ApplicationStates
from app.keyboards.reply import (
    main_menu_keyboard, subject_keyboard, confirm_keyboard, cancel_keyboard
)
from app.keyboards.inline import application_actions_keyboard
from app.services import get_or_create_user, create_application
from app.utils import format_application_summary, format_admin_notification
from app.config import settings

router = Router()


@router.message(F.text == "📝 Записаться на урок")
async def start_application(message: Message, state: FSMContext):
    """Начало записи на урок."""
    await state.set_state(ApplicationStates.name)
    await message.answer(
        "📝 <b>Запись на пробный урок</b>\n\n"
        "Шаг 1 из 7\n\n"
        "Введите ваше <b>имя</b>:",
        parse_mode="HTML",
        reply_markup=cancel_keyboard(),
    )


@router.message(F.text == "❌ Отмена", ApplicationStates)
async def cancel_application(message: Message, state: FSMContext):
    """Отмена записи в любой момент."""
    await state.clear()
    await message.answer(
        "❌ Запись отменена.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(ApplicationStates.name)
async def process_name(message: Message, state: FSMContext):
    """Шаг 1: имя."""
    if not message.text or len(message.text.strip()) < 2:
        await message.answer("⚠️ Введите корректное имя (минимум 2 символа).")
        return
    await state.update_data(name=message.text.strip())
    await state.set_state(ApplicationStates.age)
    await message.answer(
        "Шаг 2 из 7\n\n"
        "Введите ваш <b>возраст</b>:",
        parse_mode="HTML",
    )


@router.message(ApplicationStates.age)
async def process_age(message: Message, state: FSMContext):
    """Шаг 2: возраст."""
    age_text = message.text.strip() if message.text else ""
    if not age_text.isdigit() or not (5 <= int(age_text) <= 80):
        await message.answer("⚠️ Введите корректный возраст (число от 5 до 80).")
        return
    await state.update_data(age=age_text)
    await state.set_state(ApplicationStates.subject)
    await message.answer(
        "Шаг 3 из 7\n\n"
        "Выберите <b>предмет</b>:",
        parse_mode="HTML",
        reply_markup=subject_keyboard(),
    )


@router.message(ApplicationStates.subject, F.text.in_(["Физика", "Математика", "Оба предмета"]))
async def process_subject(message: Message, state: FSMContext):
    """Шаг 3: предмет."""
    await state.update_data(subject=message.text)
    await state.set_state(ApplicationStates.grade)
    await message.answer(
        "Шаг 4 из 7\n\n"
        "Введите ваш <b>класс или курс</b>\n"
        "<i>(например: 9 класс, 1 курс)</i>:",
        parse_mode="HTML",
        reply_markup=cancel_keyboard(),
    )


@router.message(ApplicationStates.subject)
async def process_subject_invalid(message: Message):
    """Неверный выбор предмета."""
    await message.answer("⚠️ Пожалуйста, выберите предмет с помощью кнопок.")


@router.message(ApplicationStates.grade)
async def process_grade(message: Message, state: FSMContext):
    """Шаг 4: класс/курс."""
    if not message.text or len(message.text.strip()) < 1:
        await message.answer("⚠️ Введите класс или курс.")
        return
    await state.update_data(grade=message.text.strip())
    await state.set_state(ApplicationStates.goal)
    await message.answer(
        "Шаг 5 из 7\n\n"
        "Укажите <b>цель занятий</b>\n"
        "<i>Например: ЕГЭ, ОГЭ, повышение успеваемости, олимпиада, ВУЗ</i>:",
        parse_mode="HTML",
    )


@router.message(ApplicationStates.goal)
async def process_goal(message: Message, state: FSMContext):
    """Шаг 5: цель."""
    if not message.text or len(message.text.strip()) < 2:
        await message.answer("⚠️ Опишите вашу цель.")
        return
    await state.update_data(goal=message.text.strip())
    await state.set_state(ApplicationStates.available_time)
    await message.answer(
        "Шаг 6 из 7\n\n"
        "Укажите <b>удобное время</b> для занятий\n"
        "<i>Например: будни после 17:00, выходные утром</i>:",
        parse_mode="HTML",
    )


@router.message(ApplicationStates.available_time)
async def process_time(message: Message, state: FSMContext):
    """Шаг 6: удобное время."""
    if not message.text or len(message.text.strip()) < 2:
        await message.answer("⚠️ Укажите удобное время.")
        return
    await state.update_data(available_time=message.text.strip())
    await state.set_state(ApplicationStates.contact)
    await message.answer(
        "Шаг 7 из 7\n\n"
        "Введите ваш <b>Telegram</b> для связи\n"
        "<i>Например: @username</i>:",
        parse_mode="HTML",
    )


@router.message(ApplicationStates.contact)
async def process_contact(message: Message, state: FSMContext):
    """Шаг 7: контакт для связи."""
    if not message.text or len(message.text.strip()) < 2:
        await message.answer("⚠️ Введите ваш Telegram.")
        return
    await state.update_data(contact=message.text.strip())
    data = await state.get_data()
    await state.set_state(ApplicationStates.confirm)

    summary = format_application_summary(data)
    await message.answer(
        f"{summary}\n\n"
        "Всё верно? Подтвердите заявку или вернитесь к изменениям.",
        parse_mode="HTML",
        reply_markup=confirm_keyboard(),
    )


@router.message(ApplicationStates.confirm, F.text == "✅ Подтвердить")
async def confirm_application(message: Message, state: FSMContext, session: AsyncSession):
    """Подтверждение и сохранение заявки."""
    data = await state.get_data()
    await state.clear()

    # Получаем пользователя из БД
    user = await get_or_create_user(
        session,
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
    )

    # Сохраняем заявку
    app = await create_application(session, user.id, data)

    await message.answer(
        "✅ <b>Заявка успешно отправлена!</b>\n\n"
        "Константин свяжется с вами в ближайшее время.\n"
        "Если хотите ускорить процесс — напишите напрямую 📞",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(),
    )

    # Уведомление администратору
    notification = format_admin_notification(app, message.from_user.id)
    try:
        await message.bot.send_message(
            chat_id=settings.admin_id,
            text=notification,
            parse_mode="HTML",
            reply_markup=application_actions_keyboard(app.id),
        )
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Ошибка отправки уведомления: {e}")


@router.message(ApplicationStates.confirm, F.text == "✏️ Изменить")
async def edit_application(message: Message, state: FSMContext):
    """Начать заново."""
    await state.clear()
    await message.answer(
        "🔄 Начнём заново. Введите ваше имя:",
        reply_markup=cancel_keyboard(),
    )
    await state.set_state(ApplicationStates.name)
