"""
Вспомогательные функции.
"""
from app.database.models import Application, ApplicationStatus
from datetime import datetime


def format_application(app: Application) -> str:
    """Форматирует заявку для отображения."""
    status_emoji = {
        ApplicationStatus.new: "🆕",
        ApplicationStatus.in_progress: "🔄",
        ApplicationStatus.completed: "✅",
        ApplicationStatus.rejected: "❌",
    }
    status_label = {
        ApplicationStatus.new: "Новая",
        ApplicationStatus.in_progress: "В работе",
        ApplicationStatus.completed: "Завершена",
        ApplicationStatus.rejected: "Отклонена",
    }
    emoji = status_emoji.get(app.status, "❓")
    label = status_label.get(app.status, app.status)

    return (
        f"{emoji} Заявка #{app.id} — {label}\n\n"
        f"👤 Имя: {app.name}\n"
        f"🎂 Возраст: {app.age}\n"
        f"📚 Предмет: {app.subject}\n"
        f"🏫 Класс/курс: {app.grade}\n"
        f"🎯 Цель: {app.goal}\n"
        f"⏰ Удобное время: {app.available_time}\n"
        f"📱 Telegram: {app.contact}\n"
        f"📅 Дата: {app.created_at.strftime('%d.%m.%Y %H:%M')}\n"
        f"🆔 User ID: {app.user.telegram_id if app.user else 'N/A'}"
    )


def format_application_summary(data: dict) -> str:
    """Форматирует данные заявки перед подтверждением."""
    return (
        "📋 <b>Ваша заявка:</b>\n\n"
        f"👤 Имя: {data['name']}\n"
        f"🎂 Возраст: {data['age']}\n"
        f"📚 Предмет: {data['subject']}\n"
        f"🏫 Класс/курс: {data['grade']}\n"
        f"🎯 Цель: {data['goal']}\n"
        f"⏰ Удобное время: {data['available_time']}\n"
        f"📱 Telegram: {data['contact']}"
    )


def format_admin_notification(app: Application, user_telegram_id: int) -> str:
    """Уведомление администратору о новой заявке."""
    return (
        "🔔 <b>Новая заявка!</b>\n\n"
        f"Имя: {app.name}\n"
        f"Возраст: {app.age}\n"
        f"Предмет: {app.subject}\n"
        f"Класс/курс: {app.grade}\n"
        f"Цель: {app.goal}\n"
        f"Удобное время: {app.available_time}\n"
        f"Telegram: {app.contact}\n"
        f"Дата: {app.created_at.strftime('%d.%m.%Y %H:%M')}\n"
        f"ID пользователя: {user_telegram_id}"
    )


def get_file_type(message) -> str | None:
    """Определяет тип файла из сообщения."""
    if message.document:
        mime = message.document.mime_type or ""
        if "pdf" in mime:
            return "pdf"
        if "word" in mime or "docx" in mime or "document" in mime:
            return "docx"
        return "document"
    if message.photo:
        return "photo"
    return None


def get_file_id(message) -> str | None:
    """Извлекает file_id из сообщения."""
    if message.document:
        return message.document.file_id
    if message.photo:
        return message.photo[-1].file_id  # Берём наибольшее разрешение
    return None
