# Contact Parser
Парсер контактов с веб-сайтов.

## Установка зависимостей
```bash
pip install -r requirements.txt
```

## Запуск парсера через командную строку
Использование: python main.py <start_url>
Пример:
```bash
python main.py https://example.com
```

## Использование модуля
```
from src.parser import WebsiteContactParser

parser = WebsiteContactParser()
start_url = "https://example.com"
result = parser.parse(start_url)
print(result)
```

## Тестирование

1. Установите основные пакеты (модули) из корня проекта
pip install -e . 
Теперь можно запускать тесты из любой директории проекта - классы любого пакета будут доступны во всех других пакетах
2. Установите зависимости для тестирования (Pytest)
pip install -r requirements-dev.txt
3. Запустите тесты
python -m pytest tests/

Запустите тесты отдельно при необходимости
- Тест парсера
python -m pytest tests/test_parser.py -v
- Тест извлечения email и телефонов
python -m pytest tests/test_extractors.py -v

## Использование API
После запуска откройте в браузере:
- Swagger UI (интерактивная документация): http://127.0.0.1:8000/docs
- ReDoc (альтернативная документация): http://127.0.0.1:8000/redoc

### Работа с API в Swagger:
1. В Swagger UI найдите эндпоинт POST /parse
2. Нажмите "Try it out"
3. В поле start_url введите https://example.com
4. Нажмите "Execute"
5. API вернёт task_id — используйте его для проверки статуса и получения результатов

## Запуск в Docker
1. Скопируйте .env
cp .env.example .env
Отредактируйте .env при необходимости
2. Запустите все сервисы
docker-compose up -d
3. Проверьте статус
docker-compose ps
4. Остановка
docker-compose down
5. Остановка с удалением данных
docker-compose down -v

### Доступные сервисы после запуска
- FastAPI + Swagger: http://localhost:8000/docs
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- Flower (мониторинг Celery): http://localhost:5555
- API Health: http://localhost:8000/health

### Миграция с предыдущей версии
1. Сохраните ваш существующий парсер (src/parser.py)
2. Скопируйте все новые файлы
3. Запустите docker-compose up -d
- Все данные теперь хранятся в PostgreSQL