"""
Административный раздел: управление учебными материалами.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.middlewares.admin_filter import IsAdmin
from app.keyboards.reply.admin_keyboards import (
    admin_main_keyboard, admin_cancel_keyboard, material_category_admin_keyboard
)
from app.keyboards.inline import delete_material_keyboard
from app.services import add_material, get_all_materials, delete_material
from app.states import MaterialStates
from app.utils import get_file_type, get_file_id

router = Router()
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())

VALID_CATEGORIES = {"Физика", "Математика", "ЕГЭ", "ОГЭ", "Студентам"}


@router.message(F.text == "📚 Материалы")
async def admin_materials_menu(message: Message):
    """Меню управления материалами."""
    await message.answer(
        "📚 <b>Управление материалами</b>\n\n"
        "Выберите действие:",
        parse_mode="HTML",
    )
    await message.answer(
        "Используйте команды:\n"
        "• Нажмите «Добавить материал» чтобы загрузить файл\n"
        "• Нажмите «Все материалы» для просмотра и удаления",
    )
    # Показываем список с кнопками удаления
    from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Добавить материал")],
            [KeyboardButton(text="📋 Все материалы")],
            [KeyboardButton(text="⬅️ Назад в панель")],
        ],
        resize_keyboard=True,
    )
    await message.answer("Действие:", reply_markup=kb)


@router.message(F.text == "⬅️ Назад в панель")
async def back_to_admin(message: Message):
    await message.answer("Главное меню панели", reply_markup=admin_main_keyboard())


@router.message(F.text == "➕ Добавить материал")
async def start_add_material(message: Message, state: FSMContext):
    """Начало добавления материала."""
    await state.set_state(MaterialStates.title)
    await message.answer(
        "📎 Добавление материала\n\nШаг 1: Введите <b>название</b> материала:",
        parse_mode="HTML",
        reply_markup=admin_cancel_keyboard(),
    )


@router.message(F.text == "❌ Отмена", MaterialStates)
async def cancel_add_material(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Отменено.", reply_markup=admin_main_keyboard())


@router.message(MaterialStates.title)
async def process_material_title(message: Message, state: FSMContext):
    if not message.text:
        await message.answer("⚠️ Введите название.")
        return
    await state.update_data(title=message.text.strip())
    await state.set_state(MaterialStates.category)
    await message.answer(
        "Шаг 2: Выберите <b>категорию</b>:",
        parse_mode="HTML",
        reply_markup=material_category_admin_keyboard(),
    )


@router.message(MaterialStates.category)
async def process_material_category(message: Message, state: FSMContext):
    category = message.text.strip() if message.text else ""
    if category not in VALID_CATEGORIES:
        await message.answer("⚠️ Выберите категорию с помощью кнопок.")
        return
    await state.update_data(category=category)
    await state.set_state(MaterialStates.file)
    await message.answer(
        "Шаг 3: Загрузите <b>файл</b> (PDF, DOCX, JPG, PNG):",
        parse_mode="HTML",
        reply_markup=admin_cancel_keyboard(),
    )


@router.message(MaterialStates.file)
async def process_material_file(message: Message, state: FSMContext, session: AsyncSession):
    """Сохранение файла материала."""
    file_type = get_file_type(message)
    file_id = get_file_id(message)

    if not file_id or not file_type:
        await message.answer("⚠️ Отправьте файл (документ или изображение).")
        return

    data = await state.get_data()
    await state.clear()

    material = await add_material(
        session,
        title=data["title"],
        category=data["category"],
        file_id=file_id,
        file_type=file_type,
    )

    await message.answer(
        f"✅ Материал «{material.title}» добавлен в категорию «{material.category}»!",
        reply_markup=admin_main_keyboard(),
    )


@router.message(F.text == "📋 Все материалы")
async def show_all_materials(message: Message, session: AsyncSession):
    """Просмотр всех материалов с возможностью удаления."""
    materials = await get_all_materials(session)
    if not materials:
        await message.answer("😕 Материалов пока нет.")
        return

    await message.answer(f"📚 Всего материалов: <b>{len(materials)}</b>", parse_mode="HTML")
    for mat in materials:
        text = (
            f"📎 <b>{mat.title}</b>\n"
            f"Категория: {mat.category} | Тип: {mat.file_type}\n"
            f"Добавлен: {mat.created_at.strftime('%d.%m.%Y')}"
        )
        await message.answer(
            text,
            parse_mode="HTML",
            reply_markup=delete_material_keyboard(mat.id),
        )


@router.callback_query(F.data.startswith("del_material:"))
async def handle_delete_material(callback: CallbackQuery, session: AsyncSession):
    """Удаление материала."""
    material_id = int(callback.data.split(":")[1])
    deleted = await delete_material(session, material_id)
    if deleted:
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.message.edit_text(callback.message.text + "\n\n🗑 <i>Удалён</i>", parse_mode="HTML")
        await callback.answer("Материал удалён.")
    else:
        await callback.answer("Материал не найден.", show_alert=True)
