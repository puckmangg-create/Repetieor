"""
Обработчики разделов «О преподавателе», «Стоимость», «Связаться».
"""
from aiogram import Router, F
from aiogram.types import Message

from app.config import settings, TEACHER_INFO

router = Router()


@router.message(F.text == "📖 О преподавателе")
async def about_teacher(message: Message):
    """Информация о преподавателе."""
    info = TEACHER_INFO
    subjects = " | ".join(info["subjects"])
    directions = "\n".join(f"  • {d}" for d in info["directions"])
    formats = " | ".join(info["formats"])

    text = (
        f"👨‍🏫 <b>{info['name']}</b>\n\n"
        f"🎓 <b>Образование:</b>\n  {info['education']}\n\n"
        f"⏳ <b>Опыт:</b>\n  {info['experience']}\n\n"
        f"📚 <b>Предметы:</b>\n  {subjects}\n\n"
        f"🎯 <b>Направления подготовки:</b>\n{directions}\n\n"
        f"💻 <b>Формат занятий:</b>\n  {formats}\n\n"
        "📝 <i>Записывайтесь на бесплатный пробный урок прямо сейчас!</i>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "💰 Стоимость занятий")
async def price_list(message: Message):
    """Стоимость занятий."""
    text = (
        "💰 <b>Стоимость занятий</b>\n\n"
        "📌 <b>Индивидуальные занятия:</b>\n\n"
        
        f" ⏱ 45 минут — <b>{settings.price_45} ₽</b>\n"
        f" ⏱ 60 минут — <b>{settings.price_60} ₽</b>\n"
        f" ⏱ 90 минут — <b>{settings.price_90} ₽</b>\n"
        f" ⏱ 120 минут — <b>{settings.price_120} ₽</b>\n\n"
        
        "✅ Первый пробный урок — <b>бесплатно!</b>\n\n"
        "📩 Для записи нажмите <b>📝 Записаться на урок</b>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "📞 Связаться")
async def contacts(message: Message):
    """Контактная информация."""
    text = (
        "📞 <b>Связаться с преподавателем</b>\n\n"
        f"💬 Telegram: {settings.telegram_link}\n"
        f"📱 WhatsApp: {settings.whatsapp_link}\n"
        f"📧 Email: {settings.email}\n\n"
        "<i>Обычно отвечаю в течение часа.</i>"
    )
    await message.answer(text, parse_mode="HTML", disable_web_page_preview=True)
