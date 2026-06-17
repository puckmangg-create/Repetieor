"""
Модели базы данных (SQLAlchemy 2.x, декларативный стиль).
Совместимы с SQLite и PostgreSQL.
"""
from datetime import datetime
from sqlalchemy import (
    BigInteger, Integer, String, Text, DateTime,
    ForeignKey, Enum as SAEnum
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import enum


class Base(DeclarativeBase):
    pass


class ApplicationStatus(str, enum.Enum):
    new = "new"
    in_progress = "in_progress"
    completed = "completed"
    rejected = "rejected"


class User(Base):
    """Зарегистрированные пользователи бота."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    first_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    applications: Mapped[list["Application"]] = relationship(back_populates="user")
    reviews: Mapped[list["Review"]] = relationship(back_populates="user")


class Application(Base):
    """Заявки на пробный урок."""
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(128))
    age: Mapped[str] = mapped_column(String(16))
    subject: Mapped[str] = mapped_column(String(64))
    grade: Mapped[str] = mapped_column(String(64))
    goal: Mapped[str] = mapped_column(String(256))
    available_time: Mapped[str] = mapped_column(String(256))
    contact: Mapped[str] = mapped_column(String(128))
    status: Mapped[ApplicationStatus] = mapped_column(
        SAEnum(ApplicationStatus), default=ApplicationStatus.new
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="applications")


class Review(Base):
    """Отзывы пользователей."""
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="reviews")


class Material(Base):
    """Учебные материалы."""
    __tablename__ = "materials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(256))
    category: Mapped[str] = mapped_column(String(64))
    file_id: Mapped[str] = mapped_column(String(256))  # Telegram file_id
    file_type: Mapped[str] = mapped_column(String(16))  # pdf, docx, jpg, png
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
