"""
Обработчики раздела «Учебные материалы» для пользователей.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from app.keyboards.reply import materials_category_keyboard, main_menu_keyboard
from app.keyboards.inline import materials_pagination_keyboard
from app.services import get_materials_by_category, CATEGORY_MAP

router = Router()

CATEGORY_LABELS = {
    "⚛️ Физика": "Физика",
    "📐 Математика": "Математика",
    "📊 ЕГЭ": "ЕГЭ",
    "📋 ОГЭ": "ОГЭ",
    "🎓 Студентам": "Студентам",
}

FILE_TYPE_EMOJI = {
    "pdf": "📄",
    "docx": "📝",
    "photo": "🖼",
    "document": "📎",
}


@router.message(F.text == "📚 Учебные материалы")
async def show_materials_categories(message: Message):
    """Показывает категории материалов."""
    await message.answer(
        "📚 <b>Учебные материалы</b>\n\nВыберите категорию:",
        parse_mode="HTML",
        reply_markup=materials_category_keyboard(),
    )


@router.message(F.text.in_(CATEGORY_LABELS.keys()))
async def show_materials_by_category(message: Message, session: AsyncSession):
    """Показывает материалы выбранной категории."""
    category = CATEGORY_LABELS.get(message.text, message.text)
    await _show_materials_page(message, session, category, page=0)


@router.callback_query(F.data.startswith("mat_page:"))
async def paginate_materials(callback: CallbackQuery, session: AsyncSession):
    """Пагинация материалов."""
    _, category, page_str = callback.data.split(":")
    page = int(page_str)
    materials, total_pages = await get_materials_by_category(session, category, page)

    if not materials:
        await callback.answer("Материалы не найдены.", show_alert=True)
        return

    for mat in materials:
        emoji = FILE_TYPE_EMOJI.get(mat.file_type, "📎")
        caption = f"{emoji} <b>{mat.title}</b>\nКатегория: {mat.category}"
        try:
            if mat.file_type == "photo":
                await callback.message.answer_photo(
                    mat.file_id, caption=caption, parse_mode="HTML"
                )
            else:
                await callback.message.answer_document(
                    mat.file_id, caption=caption, parse_mode="HTML"
                )
        except Exception:
            await callback.message.answer(
                f"{caption}\n⚠️ Файл временно недоступен", parse_mode="HTML"
            )

    if total_pages > 1:
        await callback.message.answer(
            f"Страница {page + 1} из {total_pages}",
            reply_markup=materials_pagination_keyboard(page, total_pages, category),
        )
    await callback.answer()


async def _show_materials_page(
    message: Message, session: AsyncSession, category: str, page: int
):
    """Вспомогательная функция: показывает страницу материалов."""
    materials, total_pages = await get_materials_by_category(session, category, page)

    if not materials:
        await message.answer(
            f"😕 В категории «{category}» пока нет материалов.\n"
            "Загляните позже!",
            reply_markup=materials_category_keyboard(),
        )
        return

    await message.answer(
        f"📚 <b>{category}</b> — материалы ({page + 1}/{total_pages}):",
        parse_mode="HTML",
    )

    for mat in materials:
        emoji = FILE_TYPE_EMOJI.get(mat.file_type, "📎")
        caption = f"{emoji} <b>{mat.title}</b>\nКатегория: {mat.category}"
        try:
            if mat.file_type == "photo":
                await message.answer_photo(
                    mat.file_id, caption=caption, parse_mode="HTML"
                )
            else:
                await message.answer_document(
                    mat.file_id, caption=caption, parse_mode="HTML"
                )
        except Exception:
            await message.answer(
                f"{caption}\n⚠️ Файл временно недоступен", parse_mode="HTML"
            )

    if total_pages > 1:
        await message.answer(
            f"Страница {page + 1} из {total_pages}",
            reply_markup=materials_pagination_keyboard(page, total_pages, category),
        )
