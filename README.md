# BizScore Pro ML

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![Swagger](https://img.shields.io/badge/Swagger-OpenAPI-green.svg)](http://localhost:8000/docs)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-black.svg)](https://github.com/speculum-factorem/bizscore-pro-ml.git)

## Описание

**BizScore Pro ML** — ML-сервис для автоматизированного скоринга бизнесов. Сервис предоставляет REST API для оценки кредитоспособности компаний на основе машинного обучения и бизнес-логики. Платформа обеспечивает быструю и точную оценку рисков при принятии решений о кредитовании бизнеса.

### Основная цель

Сервис решает проблему **автоматизации и объективности** в процессе оценки кредитоспособности бизнесов, предоставляя:

- **Автоматизированный скоринг** на основе ML-моделей
- **Быструю обработку** заявок (единичных и пакетных)
- **Прозрачность решений** с объяснением факторов
- **Масштабируемость** для обработки больших объемов данных

## Архитектура

### Модульная архитектура:

1. **API Layer** (`src/api/`)

   - REST API эндпоинты (FastAPI)
   - Валидация входных данных (Pydantic)
   - Обработка запросов и ответов
   - Swagger документация

2. **Services Layer** (`src/services/`)

   - **ScoringService** - основной сервис скоринга
   - **TrainingService** - обучение и переобучение моделей
   - Бизнес-логика обработки заявок

3. **Models Layer** (`src/models/`)

   - **BusinessScoringModel** - ML модель для скоринга
   - **FeatureEngineering** - инженерия признаков
   - Логика предсказаний и расчета рисков

4. **Utils Layer** (`src/utils/`)
   - Конфигурация (config.py)
   - Логирование (logger.py)
   - Утилиты

### Архитектурная диаграмма

```
┌─────────────────────────────────────────────────────────────────┐
│                         Клиенты (Web/Mobile/API)                │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐   │
│  │   Routes     │  │  Schemas     │  │   Middleware         │   │
│  │   (API)      │  │  (Validation)│  │   (CORS, Logging)    │   │
│  └──────────────┘  └──────────────┘  └──────────────────────┘   │
└───────┬──────────────┬──────────────┬──────────────┬────────────┘
        │              │              │              │
        ▼              ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Scoring     │ │  Training    │ │   Models     │ │   Utils      │
│  Service     │ │  Service     │ │   (ML)       │ │   (Config,   │
│              │ │              │ │              │ │    Logger)   │
└──────┬───────┘ └──────┬───────┘ └──────┬───────┘ └──────┬───────┘
       │                │                │                │
       ▼                ▼                ▼                ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   Business   │ │  Training    │ │  Feature     │ │   Logs/      │
│   Scoring    │ │  Data        │ │  Engineering │ │   Models     │
│   Model      │ │  Generation  │ │              │ │   Storage    │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
```

### Поток данных

1. **Получение заявки**: Клиент → FastAPI → Валидация (Pydantic) → ScoringService
2. **Обработка**: ScoringService → Feature Engineering → ML Model → Расчет скора
3. **Принятие решения**: Расчет риска → Определение решения → Расчет параметров кредита
4. **Логирование**: JSON Logger → Файлы логов (структурированное логирование)
5. **Ответ**: ScoringResponse → FastAPI → Клиент

## Сущности и их жизненный цикл

### 1. ScoringRequest (Заявка на скоринг)

**Описание**: Входные данные для оценки кредитоспособности бизнеса.

**Основные атрибуты**:

- `companyName` - название компании
- `inn` - ИНН (10 или 12 цифр)
- `businessType` - тип бизнеса (LLC, INDIVIDUAL_ENTREPRENEUR, JSC)
- `yearsInBusiness` - лет в бизнесе
- `annualRevenue` - годовая выручка
- `requestedAmount` - запрашиваемая сумма
- `employeeCount` - количество сотрудников
- `hasExistingLoans` - есть существующие кредиты
- `existingLoanAmount` - сумма существующих кредитов

**Валидация**:

- ИНН должен содержать только цифры (10 или 12 символов)
- Запрашиваемая сумма не может превышать 5x годовой выручки
- Все числовые поля должны быть неотрицательными

### 2. ScoringResponse (Результат скоринга)

**Описание**: Результат оценки кредитоспособности.

**Основные атрибуты**:

- `score` - скоринговый балл (0-1000)
- `risk_level` - уровень риска (VERY_LOW, LOW, MEDIUM, HIGH, VERY_HIGH)
- `decision` - решение (APPROVED, MANUAL_REVIEW, REJECTED)
- `approved_amount` - одобренная сумма
- `interest_rate` - процентная ставка
- `term_months` - срок кредита в месяцах
- `factors` - факторы, повлиявшие на решение
- `probability_of_default` - вероятность дефолта
- `processing_time_ms` - время обработки

**Логика принятия решений**:

- `score >= 700` → APPROVED
- `550 <= score < 700` → MANUAL_REVIEW (с дополнительными проверками)
- `score < 550` → REJECTED

### 3. BusinessScoringModel (ML Модель)

**Описание**: Модель машинного обучения для расчета скорингового балла.

**Типы моделей**:

- **BusinessLogicModel** - упрощенная модель на основе бизнес-правил
- **RandomForestModel** - модель на основе Random Forest (для расширенной версии)

**Признаки модели**:

- Финансовые: выручка, долговая нагрузка, соотношения
- Стабильность: возраст бизнеса, размер компании
- Тип бизнеса: организационно-правовая форма

**Расчет скора**:

1. Базовый скор (500)
2. Бонусы: возраст бизнеса, выручка, количество сотрудников, отсутствие кредитов
3. Штрафы: высокая долговая нагрузка, большая запрашиваемая сумма
4. Нормализация: ограничение диапазона 300-900

### 4. TrainingService (Сервис обучения)

**Описание**: Сервис для обучения и переобучения моделей.

**Функции**:

- Генерация тренировочных данных
- Обучение модели
- Сохранение модели
- Оценка качества модели (MAE, RMSE, R²)

**Жизненный цикл обучения**:

```
Генерация данных → Создание признаков → Обучение модели →
Оценка качества → Сохранение модели → Обновление версии
```

## Быстрый старт

### Предварительные требования

- Python 3.9 или выше
- pip
- (Опционально) Docker и Docker Compose

### Установка и запуск

1. **Клонируйте репозиторий:**

```bash
git clone git@github.com:speculum-factorem/bizscore-pro-ml.git
cd bizscore-pro-ml
```

2. **Создайте виртуальное окружение:**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python -m venv venv
source venv/bin/activate
```

3. **Установите зависимости:**

```bash
pip install -r requirements/base.txt
```

4. **Создайте необходимые директории:**

```bash
mkdir -p logs models
```

5. **Запустите сервис:**

```bash
# С автоперезагрузкой
python scripts/start_service.py --reload

# Или напрямую через uvicorn
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

6. **Проверьте работоспособность:**

```bash
curl http://localhost:8000/health
```

### Запуск через Docker

1. **Соберите Docker образ:**

```bash
docker build -t bizscore-pro-ml -f docker/Dockerfile .
```

2. **Запустите контейнер:**

```bash
docker run -d -p 8000:8000 --name bizscore bizscore-pro-ml
```

3. **Проверьте статус:**

```bash
docker ps
curl http://localhost:8000/health
```

## API Документация

### Swagger UI

После запуска сервиса, интерактивная документация доступна по адресу:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Основные эндпоинты

#### Проверка работоспособности

```bash
GET /health
GET /
```

**Ответ:**

```json
{
  "status": "healthy",
  "service": "BizScore Pro ML",
  "version": "2.0.0",
  "timestamp": "2024-01-15T14:30:25Z"
}
```

#### Скоринг одной заявки

```bash
POST /api/v1/score
Content-Type: application/json

{
  "companyName": "ООО 'ТехноПрогресс'",
  "inn": "1234567890",
  "businessType": "LLC",
  "yearsInBusiness": 4,
  "annualRevenue": 7500000.00,
  "requestedAmount": 1500000.00,
  "employeeCount": 15,
  "hasExistingLoans": true,
  "existingLoanAmount": 500000.00
}
```

**Ответ:**

```json
{
  "score": 785,
  "risk_level": "LOW",
  "decision": "APPROVED",
  "approved_amount": 1500000.0,
  "interest_rate": 10.5,
  "term_months": 36,
  "factors": "growing_business; solid_revenue; stable_team",
  "probability_of_default": 0.045,
  "processing_time_ms": 150,
  "model_version": "2.0.0",
  "timestamp": "2024-01-15T14:30:25Z"
}
```

#### Пакетный скоринг

```bash
POST /api/v1/score/batch
Content-Type: application/json

{
  "applications": [
    {
      "companyName": "ООО 'Стабильный Бизнес'",
      "inn": "1111111111",
      "businessType": "LLC",
      "yearsInBusiness": 8,
      "annualRevenue": 12000000.00,
      "requestedAmount": 2000000.00,
      "employeeCount": 25,
      "hasExistingLoans": false,
      "existingLoanAmount": 0.00
    }
  ]
}
```

#### Информация о модели

```bash
GET /api/v1/model/info
```

**Ответ:**

```json
{
  "version": "2.0.0",
  "is_ready": true,
  "feature_count": 6,
  "model_type": "BusinessLogicModel",
  "training_date": "2024-01-15"
}
```

#### Переобучение модели

```bash
POST /api/v1/model/retrain
```

**Ответ:**

```json
{
  "status": "retraining_started",
  "message": "Model retraining started in background",
  "timestamp": "2024-01-15T14:30:25Z"
}
```

## Тестирование

### Демо-клиент

Запустите демо-клиент для тестирования всех эндпоинтов:

```bash
python scripts/demo_client.py
```

### Ручное тестирование

```bash
# Health check
curl http://localhost:8000/health

# Скоринг
curl -X POST http://localhost:8000/api/v1/score \
  -H "Content-Type: application/json" \
  -d '{
    "companyName": "ООО Тест",
    "inn": "1234567890",
    "businessType": "LLC",
    "yearsInBusiness": 5,
    "annualRevenue": 10000000.00,
    "requestedAmount": 2000000.00,
    "employeeCount": 20,
    "hasExistingLoans": false,
    "existingLoanAmount": 0.00
  }'
```

### Unit тесты

```bash
# Запуск всех тестов
pytest tests/

# Запуск конкретного теста
pytest tests/test_scoring.py
```

## Логирование

### Структура логов

Сервис использует структурированное логирование с помощью Loguru:

- **Консольные логи**: цветной вывод с уровнем INFO и выше
- **Файловые логи**: `logs/bizscore_YYYY-MM-DD.log` (уровень DEBUG)
- **Логи ошибок**: `logs/errors_YYYY-MM-DD.log` (только ERROR)

### JSON логирование

Для интеграции с системами мониторинга используется JSON формат:

```json
{
  "timestamp": "2024-01-15T14:30:25Z",
  "level": "INFO",
  "service": "bizscore_ml",
  "event": "prediction",
  "application_id": 12345,
  "score": 785,
  "decision": "APPROVED",
  "processing_time_ms": 150,
  "model_version": "2.0.0"
}
```

### Формат логов

```
YYYY-MM-DD HH:mm:ss | LEVEL    | module:function:line - message
```

## Конфигурация

### Переменные окружения

Создайте файл `.env` в корне проекта:

```bash
# Логирование
LOG_LEVEL=INFO
LOG_ROTATION=10 MB
LOG_RETENTION=30 days

# Модель
MODEL_VERSION=2.0.0
MODEL_PATH=models/bizscore_model.pkl

# API
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=false
```

### Настройки сервиса

Основные настройки находятся в `src/utils/config.py` и могут быть переопределены через переменные окружения.

## Технологический стек

### Backend

- **FastAPI 0.104** - современный веб-фреймворк для API
- **Pydantic 2.5** - валидация данных
- **Uvicorn** - ASGI сервер
- **Loguru** - продвинутое логирование

### Machine Learning

- **scikit-learn 1.3** - ML библиотека
- **pandas 2.1** - обработка данных
- **numpy 1.24** - численные вычисления
- **joblib** - сохранение моделей

### Инструменты разработки

- **Python 3.9+** - язык программирования
- **Docker** - контейнеризация
- **pytest** - тестирование

## Архитектурные паттерны

### Используемые паттерны:

1. **Layered Architecture**

   - Разделение на слои (API, Services, Models, Utils)
   - Четкое разделение ответственности

2. **Service Layer Pattern**

   - Бизнес-логика в сервисах
   - Независимость от фреймворков

3. **Repository Pattern** (готовность)

   - Абстракция доступа к данным
   - Легкая замена источников данных

4. **Factory Pattern**
   - Создание моделей и сервисов
   - Гибкость в выборе реализации

## Мониторинг и метрики

### Health Checks

- `/health` - базовая проверка работоспособности
- `/api/v1/model/info` - информация о модели

### Метрики производительности

- Время обработки запроса (`processing_time_ms`)
- Количество обработанных заявок
- Версия модели
- Статус модели (готовность)

### Логирование метрик

Все запросы логируются в структурированном формате для последующего анализа.

## Безопасность

### Валидация данных

- Строгая валидация входных данных через Pydantic
- Проверка ИНН (формат и контрольная сумма)
- Проверка бизнес-правил (соотношения сумм)

### CORS

Настроен CORS middleware для работы с веб-клиентами (в production следует ограничить origins).

### Обработка ошибок

- Централизованная обработка исключений
- Структурированные сообщения об ошибках
- Логирование всех ошибок

## Развертывание

### Production рекомендации

1. **Используйте переменные окружения** для конфигурации
2. **Настройте reverse proxy** (nginx) перед FastAPI
3. **Используйте несколько workers** для uvicorn
4. **Настройте мониторинг** и алертинг
5. **Регулярно обновляйте модель** на новых данных

### Docker Compose (пример)

```yaml
version: "3.8"
services:
  bizscore:
    build: .
    ports:
      - "8000:8000"
    environment:
      - LOG_LEVEL=INFO
    volumes:
      - ./logs:/app/logs
      - ./models:/app/models
```

**Упрощенная модель** - текущая версия использует бизнес-логику вместо полной ML модели
