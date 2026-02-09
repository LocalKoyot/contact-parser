# Website Contact Parser 🕷️

Производственный микросервис для парсинга контактных
данных (email и телефоны) с веб-сайтов. 
Соответствует ТЗ, поддерживает асинхронную обработку 
через Celery, имеет REST API с Swagger документацией 
и полностью контейнеризован с Docker.

## 🚀 Ключевые особенности

- 🔍 Полное соответствие ТЗ: Синхронный эндпоинт
/parse-sync/ возвращает данные ровно в формате, 
указанном в тестовом задании.
- ⚡ Два режима работы:
  - Синхронный (/parse-sync/) - мгновенный ответ, идеально для ТЗ и небольших сайтов
  - Асинхронный (/parse/) - через Celery для больших сайтов, с отслеживанием статуса
- 🎯 Умный парсинг: Поддержка российских форматов телефонов, mailto/tel ссылок, HTML-сущностей
- 📊 Production-ready: PostgreSQL для хранения результатов, Redis для очередей, мониторинг через Flower
- 🐳 Контейнеризация: Полная Docker-сборка, однокомандный запуск всех сервисов
- 📝 Автодокументация: Swagger UI и ReDoc доступны автоматически
- 💾 Управление результатами: Автоматическое сохранение JSON в папку results/, игнорируемую Git

## 🏗️ Архитектура проекта
```
contact_parser/
├── docker-compose.yml          # Оркестрация всех сервисов
├── Dockerfile                  # Образ для API
├── celery_worker.dockerfile    # Образ для Celery воркеров
├── .env.example                # Шаблон конфигурации
├── requirements.txt            # Зависимости Python
├── src/                        # Исходный код
│   ├── api.py                  # FastAPI приложение с эндпоинтами
│   ├── parser.py               # Основной класс парсера (WebsiteContactParser)
│   ├── extractors.py           # Извлечение email и телефонов
│   ├── link_processor.py       # Обработка ссылок
│   ├── network_client.py       # HTTP-клиент с retry-логикой
│   ├── validators.py           # Валидация URL и доменов
│   ├── models.py               # SQLAlchemy модели для PostgreSQL
│   ├── celery_app.py           # Конфигурация Celery
│   └── tasks.py                # Celery задачи для фоновой обработки
├── tests/                      # Тесты
├── results/                    # Папка для сохранения JSON результатов
├── logs/                       # Логи приложения
├── main.py                     # CLI интерфейс для локального запуска
└── main_api.py                 # Точка входа для запуска API сервера
```
## 📦 Зависимости

Основные технологии:
- **Python 3.11+** - основной язык
- **FastAPI** - асинхронный веб-фреймворк
- **Celery + Redis** - очередь задач и брокер сообщений
- **PostgreSQL** - хранение результатов парсинга
- **Docker + Docker Compose** - контейнеризация
- **Uvicorn** - ASGI-сервер
- **SQLAlchemy** - ORM для работы с БД
- **BeautifulSoup4** - парсинг HTML

## ⚙️ Быстрый старт

### 1. Клонирование и настройка
```bash
git clone <repository-url>
cd contact_parser
cp .env.example .env  # Настройте параметры при необходимости
```

### 2. Запуск через Docker Compose (рекомендуется)
```bash
docker-compose up -d
```
После запуска будут доступны:
- **API + Swagger**: http://localhost:8000/docs
- **Flower (мониторинг Celery)**: http://localhost:5555
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### 3. Проверка работоспособности
```bash
# Проверить статус всех контейнеров
docker-compose ps

# Просмотреть логи API
docker-compose logs api --tail=50

# Health check
curl http://localhost:8000/health
```

## 🎯 Использование

### Через Swagger UI (интерактивно)
1. Откройте http://localhost:8000/docs
2. Найдите эндпоинт POST /parse-sync/
3. Нажмите "Try it out"
4. Введите URL сайта (например, https://example.com)
5. Нажмите "Execute"
6. Получите ответ в точном формате ТЗ

### Через cURL (командная строка)
```bash
# Синхронный парсинг (формат ТЗ)
curl -X POST "http://localhost:8000/parse-sync/" \
  -H "Content-Type: application/json" \
  -d '{"start_url": "https://example.com", "max_pages": 50}'

# Асинхронный парсинг (через Celery)
curl -X POST "http://localhost:8000/parse/" \
  -H "Content-Type: application/json" \
  -d '{"start_url": "https://example.com", "max_pages": 50}'

# Проверить статус задачи
curl "http://localhost:8000/tasks/<task_id>/status"

# Получить результат
curl "http://localhost:8000/tasks/<task_id>/result"
```

### Через CLI (локально)
```bash
# Активируйте виртуальное окружение
source .venv/bin/activate  # Linux/Mac
# Или
.venv\Scripts\activate     # Windows

# Запустите парсер
python main.py https://example.com

# Результат:
# 1. JSON выводится в консоль
# 2. Файл сохраняется в папку results/
```

## 📡 API Эндпоинты

### Сравнение основных эндпоинтов

- **POST /parse-sync/** - синхронный, точное соответствие
формата ответа ТЗ, использовать для небольших сайтов, 
получения мгновенного результата
```
{"url": str, "emails": list, "phones": list}
```
- **POST /parse/** - асинхронный, Production-парсинг
через Celery, использовать для больших сайтов,
фоновой обработки
```
{"task_id": str, "status": "accepted", ...}
```
- **GET /tasks/{task_id}** - получение результата асинхронной
задачи, использовать для получения результатов после /parse/
```
выводит в ответе полный объект задачи
```
- **GET /tasks/{task_id}/status** - получение статуса задачи, 
использовать для отслеживания прогресса
```
{"task_id": str, "status": str}
```
- **GET /tasks** - получение списка всех задач, использовать
для мониторинга и отладки
```
[{task1}, {task2}, ...]
```
- **GET /health** - проверка работоспособности (Health check),
использовать для мониторинга и readiness probes
```
{"status": "healthy", ...}
```

### Формат ответа /parse-sync/ (соответствует ТЗ)
```
{
  "url": "https://example.com",
  "emails": ["contact@example.com", "support@example.com"],
  "phones": ["+79991234567"]
}
```

## ⚙️ Конфигурация

### Основные переменные окружения (файл .env)

- **DB_PASSWORD**: changeme123 - Пароль для PostgreSQL
- **DATABASE_URL**: postgresql://parser_user:changeme123@postgres/contact_parser -
URL подключения к БД
- **REDIS_URL**: redis://redis:6379/0 - URL Redis для Celery
- **CELERY_BROKER_URL**: redis://redis:6379/0 - Брокер для Celery
- **API_PORT**: 8000 - Порт FastAPI
- **MAX_PAGES_TO_CRAWL**: 50 - Максимальное количество страниц для парсинга
- **REQUEST_DELAY**: 0.5 - Pадержка между запросами (секунды)
- **REQUEST_TIMEOUT**: 15 - Таймаут HTTP-запросов
- **LOG_LEVEL**: INFO - Уровень логирования

## 🐳 Работа с Docker

### Управление сервисами
```bash
# Запуск всех сервисов
docker-compose up -d

# Остановка всех сервисов
docker-compose down

# Остановка с удалением данных
docker-compose down -v

# Пересборка и запуск
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f api
docker-compose logs -f celery_worker
docker-compose logs -f postgres
```
### Мониторинг
- **Flower**: http://localhost:5555 — мониторинг Celery задач
- **Swagger UI**: http://localhost:8000/docs — документация и тестирование API
- **ReDoc**: http://localhost:8000/redoc — альтернативная документация

## 🧪 Тестирование

```bash
# Запуск всех тестов
python -m pytest tests/ -v

# Запуск конкретного теста
python -m pytest tests/test_extractors.py -v
python -m pytest tests/test_parser.py -v

# Тестирование CLI
python main.py https://httpbin.org/html

# Тестирование API локально
python main_api.py
```

## 🔧 Разработка и отладка

### Локальная разработка без Docker
```bash
# Установка зависимостей
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Для разработки

# Создание таблиц в БД
cd src
python -c "from models import create_tables; create_tables()"

# Запуск Redis (требуется для Celery)
docker run -d -p 6379:6379 redis:7-alpine

# Запуск PostgreSQL
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=changeme123 postgres:15-alpine

# Запуск Celery worker
celery -A src.celery_app worker --loglevel=info

# Запуск API
uvicorn src.api:app --reload --port 8000
```

### Работа с базой данных
```bash
# Подключение к PostgreSQL
docker-compose exec postgres psql -U parser_user -d contact_parser

# Просмотр задач
SELECT * FROM parse_tasks ORDER BY created_at DESC LIMIT 10;

# Миграции (если потребуется)
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

## 📁 Структура результатов

При использовании CLI (main.py) результаты сохраняются в папку results/:
```
results/
├── 2024-01-15_14-30-00_example_com.json
├── 2024-01-15_15-45-00_google_com.json
└── 2024-01-16_09-20-00_github_com.json
```
Формат имени файла: YYYY-MM-DD_HH-MM-SS_domain.json

## ⚠️ Распространённые проблемы и решения

### 1. Docker не запускается
```bash
# Убедитесь, что Docker Desktop запущен
docker ps  # Должен работать без ошибок

# Если нет, запустите Docker Desktop вручную
```

### 2. Ошибка импорта в API
```
ImportError: cannot import name 'SessionLocal' from 'src.models'
```
Решение: Убедитесь, что в src/models.py определена переменная
SessionLocal:
```
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

### 3. Парсер не находит контакты
- Проверьте, что сайт не блокирует ботов (попробуйте настроить USER_AGENT)
- Увеличьте REQUEST_TIMEOUT для медленных сайтов
- Проверьте логи: docker-compose logs api

### 4. Celery задачи не выполняются
- Проверьте, что Redis запущен: docker-compose ps redis
- Проверьте логи Celery: docker-compose logs celery_worker
- Убедитесь, что Flower доступен: http://localhost:5555

### 5. Swagger не открывается
- Проверьте, что контейнер api запущен: docker-compose ps api
- Проверьте логи API: docker-compose logs api --tail=20
- Попробуйте прямую ссылку: http://localhost:8000/redoc

## 🔄 Дополнительные возможности

Настройка парсера через .env
```
# Агрессивный парсинг (быстрее, но может быть заблокирован)
REQUEST_DELAY=0.1
MAX_PAGES_TO_CRAWL=200

# Консервативный парсинг (медленнее, но стабильнее)
REQUEST_DELAY=2.0
MAX_PAGES_TO_CRAWL=20

# Прокси (если требуется)
HTTP_PROXY=http://proxy.example.com:8080
HTTPS_PROXY=http://proxy.example.com:8080
```

### Кастомные User-Agent
```
# В .env или напрямую в коде
USER_AGENT="Mozilla/5.0 (compatible; MyParser/1.0; +http://example.com)"
```

### Расширение функционала
1. Добавление новых типов контактов: Редактируйте src/extractors.py
2. Новые эндпоинты API: Добавляйте в src/api.py
3. Дополнительная обработка результатов: Модифицируйте src/tasks.py
4. Кастомные ограничения: Настройте параметры в WebsiteContactParser

## 📄 Лицензия и вклад
Проект предназначен для образовательных и коммерческих целей. При использовании соблюдайте robots.txt и условия использования целевых сайтов.

### Вклад в проект
1. Форкните репозиторий
2. Создайте ветку для вашей функции
3. Добавьте тесты для новой функциональности
4. Убедитесь, что все тесты проходят
5. Создайте Pull Request

## 📞 Поддержка
При возникновении проблем:
1. Проверьте логи соответствующих сервисов
2. Убедитесь, что все зависимости установлены
3. Проверьте корректность .env файла
4. Создайте issue в репозитории проекта

**Примечание**: Парсинг сайтов должен осуществляться в соответствии с robots.txt и условиями использования сайта. Не используйте парсер для массового сбора данных без разрешения владельцев сайтов.