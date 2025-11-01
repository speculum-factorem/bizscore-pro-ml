# BizScore Pro ML

Продвинутый ML сервис для скоринга бизнесов

## Быстрый старт

### Установка и запуск

```bash
# 1. Клонируем и настраиваем
git clone git@github.com:speculum-factorem/bizscore-pro-ml.git
cd bizscore-pro-ml

# 2. Создаем виртуальное окружение
python -m venv venv

# Активируем (Windows)
venv\Scripts\activate
# Или (Mac/Linux)
source venv/bin/activate

# 3. Устанавливаем зависимости
pip install -r requirements/base.txt

# 4. Запускаем сервис
python scripts/start_service.py --reload
```
