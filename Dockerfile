FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода
COPY template_bot.py .
COPY config.json .

# Запуск бота
CMD ["python", "template_bot.py"]
