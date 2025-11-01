FROM python:3.9-slim

WORKDIR /app

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Копируем requirements
COPY requirements/base.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r base.txt

# Копируем исходный код
COPY src/ ./src/
COPY scripts/ ./scripts/
COPY models/ ./models/

# Создаем директории
RUN mkdir -p logs data

# Экспортируем порт
EXPOSE 8000

# Переменные окружения
ENV PYTHONPATH=/app/src
ENV ENVIRONMENT=production

# Запускаем приложение
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]