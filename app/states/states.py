"""
FSM-состояния для диалогов бота.
"""
from aiogram.fsm.state import State, StatesGroup


class ApplicationStates(StatesGroup):
    """Запись на пробный урок — 8 шагов."""
    name = State()
    age = State()
    subject = State()
    grade = State()
    goal = State()
    available_time = State()
    contact = State()
    confirm = State()


class ReviewStates(StatesGroup):
    """Оставить отзыв."""
    text = State()


class BroadcastStates(StatesGroup):
    """Рассылка (для администратора)."""
    message = State()


class MaterialStates(StatesGroup):
    """Добавление учебного материала (для администратора)."""
    title = State()
    category = State()
    file = State()
