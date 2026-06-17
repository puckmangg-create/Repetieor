"""
Конфигурация приложения.
Все настройки берутся из переменных окружения (.env).
"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Telegram
    bot_token: str = Field(..., env="BOT_TOKEN")
    admin_id: int = Field(..., env="ADMIN_ID")

    # Контакты преподавателя
    telegram_link: str = Field("https://t.me/your_username", env="TELEGRAM_LINK")
    whatsapp_link: str = Field("https://wa.me/79001234567", env="WHATSAPP_LINK")
    email: str = Field("example@email.com", env="EMAIL")

    # База данных
    database_url: str = Field(
        "sqlite+aiosqlite:///./data/bot.db", env="DATABASE_URL"
    )

    # Цены
    price_45: int = Field(1000,env= "PRICE_45" )
    price_60: int = Field(1150, env="PRICE_60")
    price_90: int = Field(1650, env="PRICE_90")
    price_120: int = Field(2000, env="PRICE_120")
    # Антиспам
    spam_limit: int = 5       # максимум сообщений
    spam_window: int = 10     # за N секунд

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

# Информация о преподавателе (статические данные)
TEACHER_INFO = {
    "name": "Константин Иванов",
    "education": "Магистр физики (медицинская физика)",
    "experience": "5 лет преподавания",
    "subjects": ["Физика", "Математика"],
    "directions": [
        "ОГЭ",
        "ЕГЭ",
        "Повышение успеваемости",
        "Подготовка к контрольным",
        "Помощь студентам",
    ],
    "formats": ["Онлайн"],
}
