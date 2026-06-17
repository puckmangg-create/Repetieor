# 🎓 Бот-репетитор по физике и математике

Telegram-бот для репетитора Константина Иванова. Позволяет записываться на уроки, скачивать материалы, читать отзывы и управлять всем через административную панель.

## 📦 Стек

- Python 3.12+
- aiogram 3.x
- SQLAlchemy 2.x + aiosqlite (SQLite по умолчанию)
- Alembic (миграции)
- Docker + Docker Compose
- pydantic-settings

---

## 🚀 Быстрый старт

### 1. Клонируйте репозиторий

```bash
git clone <your-repo-url>
cd project
```

### 2. Создайте `.env` файл

```bash
cp .env.example .env
```

Откройте `.env` и заполните:

```env
BOT_TOKEN=ваш_токен_от_BotFather
ADMIN_ID=ваш_telegram_id          # Узнать можно у @userinfobot

TELEGRAM_LINK=https://t.me/ваш_username
WHATSAPP_LINK=https://wa.me/7XXXXXXXXXX
EMAIL=ваш@email.com

PRICE_60=1500
PRICE_90=2000
```

### 3. Запуск через Docker (рекомендуется)

```bash
docker compose up --build -d
```

Просмотр логов:
```bash
docker compose logs -f bot
```

Остановка:
```bash
docker compose down
```

### 4. Запуск без Docker

```bash
# Создайте виртуальное окружение
python -m venv venv
source venv/bin/activate       # Linux/macOS
# venv\Scripts\activate        # Windows

# Установите зависимости
pip install -r requirements.txt

# Запустите бота
python main.py
```

---

## 🗂 Структура проекта

```
project/
├── app/
│   ├── config/           # Настройки (settings.py)
│   ├── database/         # Модели БД и движок
│   │   ├── models.py     # User, Application, Review, Material
│   │   └── engine.py     # SQLAlchemy engine, init_db()
│   ├── handlers/
│   │   ├── user/         # Хэндлеры пользователей
│   │   │   ├── start.py        # /start, главное меню
│   │   │   ├── info.py         # О преподавателе, стоимость, контакты
│   │   │   ├── application.py  # FSM запись на урок
│   │   │   ├── reviews.py      # Отзывы + оставить отзыв
│   │   │   └── materials.py    # Учебные материалы
│   │   └── admin/        # Хэндлеры администратора
│   │       ├── admin_main.py         # /admin, статистика
│   │       ├── admin_applications.py # Управление заявками
│   │       ├── admin_users.py        # Просмотр пользователей
│   │       ├── admin_materials.py    # CRUD материалов
│   │       ├── admin_reviews.py      # Просмотр/удаление отзывов
│   │       └── admin_broadcast.py    # Рассылка
│   ├── keyboards/
│   │   ├── reply/        # ReplyKeyboard клавиатуры
│   │   └── inline/       # InlineKeyboard клавиатуры
│   ├── middlewares/
│   │   ├── middlewares.py    # DatabaseMiddleware, AntiSpamMiddleware
│   │   └── admin_filter.py  # IsAdmin фильтр
│   ├── services/         # Бизнес-логика (CRUD)
│   ├── states/           # FSM состояния
│   └── utils/            # Вспомогательные функции
├── alembic/              # Миграции БД
├── data/                 # SQLite файл (создаётся автоматически)
├── logs/                 # Логи приложения
├── main.py               # Точка входа
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## 🤖 Функции бота

### Для пользователей
| Кнопка | Функция |
|--------|---------|
| 📖 О преподавателе | ФИО, образование, опыт, направления |
| 💰 Стоимость занятий | Цены на 60 и 90 минут |
| 📝 Записаться на урок | FSM-форма из 7 шагов |
| 📚 Учебные материалы | Категории + скачивание файлов |
| ⭐ Отзывы | Просмотр + написать отзыв |
| 📞 Связаться | Telegram, WhatsApp, Email |

### Для администратора (`/admin`)
| Раздел | Функция |
|--------|---------|
| 📋 Заявки | Просмотр с фильтрами, изменение статусов |
| 👥 Пользователи | Список всех пользователей |
| 📚 Материалы | Добавление/удаление файлов |
| ⭐ Отзывы | Просмотр/удаление |
| 📢 Рассылка | Текст/фото/документ всем пользователям |
| 📊 Статистика | Счётчики по всем разделам |

---

## 🗄 Переход на PostgreSQL

1. Установите и запустите PostgreSQL
2. Создайте базу данных:
   ```sql
   CREATE DATABASE tutorbot;
   CREATE USER botuser WITH PASSWORD 'botpassword';
   GRANT ALL PRIVILEGES ON DATABASE tutorbot TO botuser;
   ```
3. Измените `DATABASE_URL` в `.env`:
   ```env
   DATABASE_URL=postgresql+asyncpg://botuser:botpassword@localhost:5432/tutorbot
   ```
4. В `docker-compose.yml` раскомментируйте секцию `db` и `depends_on`
5. Перезапустите бота

---

## 🔄 Миграции Alembic

Создать новую миграцию:
```bash
alembic revision --autogenerate -m "описание изменений"
```

Применить миграции:
```bash
alembic upgrade head
```

Откат:
```bash
alembic downgrade -1
```

> При первом запуске таблицы создаются автоматически через `init_db()`. Alembic нужен только при изменении схемы.

---

## 🛡 Безопасность

- **AntiSpam**: не более 5 сообщений за 10 секунд от одного пользователя
- **IsAdmin фильтр**: команда `/admin` доступна только ADMIN_ID
- **FSM валидация**: проверка данных на каждом шаге формы записи
- **Логирование**: все ошибки пишутся в `logs/app.log`

---

## 📝 Логи

Логи пишутся в `logs/app.log` и дублируются в stdout.

```bash
tail -f logs/app.log
```
