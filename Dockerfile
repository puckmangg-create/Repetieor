FROM python:3.12-slim

# Рабочая директория
WORKDIR /app

# Устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код
COPY . .

# Создаём директории для данных и логов
RUN mkdir -p data logs

# Запускаем бота
CMD ["python", "main.py"]
