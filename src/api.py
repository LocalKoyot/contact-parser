from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, HttpUrl
from typing import Optional, List
import logging
from .parser import WebsiteContactParser
import asyncio
import os
from dotenv import load_dotenv

# Загрузка .env конфигурации
load_dotenv()

# Настройка логирования
logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
logger = logging.getLogger(__name__)

# Инициализация FastAPI приложения
app = FastAPI(
    title="Website Contact Parser API",
    description="Асинхронный API для парсинга контактов с веб-сайтов",
    version="1.0.0"
)


# Pydantic модель для входных данных
class ParseRequest(BaseModel):
    start_url: HttpUrl  # Валидация URL
    max_pages: Optional[int] = int(os.getenv('MAX_PAGES_TO_CRAWL', 50))


# Pydantic модель для ответа
class ParseResponse(BaseModel):
    url: str
    emails: List[str] = []
    phones: List[str] = []
    pages_processed: int
    status: str


# Глобальный словарь для хранения статуса задач (вместо БД)
tasks_db = {}


# Функция для синхронного парсинга в отдельном потоке
def run_parser_sync(task_id: str, start_url: str, max_pages: int):
    try:
        parser = WebsiteContactParser(max_pages=max_pages)
        result = parser.parse(start_url)
        tasks_db[task_id] = {
            "status": "completed",
            "result": {
                "url": start_url,
                "emails": result.get("emails", []),
                "phones": result.get("phones", []),
                "pages_processed": len(parser.visited_urls)
            }
        }
    except Exception as e:
        logger.error(f"Task {task_id} failed: {e}")
        tasks_db[task_id] = {"status": "failed", "error": str(e)}


# Асинхронный эндпоинт для запуска парсинга
@app.post("/parse", response_model=dict, summary="Запустить парсинг сайта")
async def parse_website(
        request: ParseRequest,
        background_tasks: BackgroundTasks
):
    """
    Запускает асинхронный парсинг контактов с указанного сайта.

    - **start_url**: стартовый URL (обязательный)
    - **max_pages**: максимальное количество страниц для обработки (опционально)
    """
    task_id = f"task_{len(tasks_db) + 1}_{asyncio.current_task().get_name()}"

    # Сохраняем статус задачи
    tasks_db[task_id] = {"status": "processing", "start_url": str(request.start_url)}

    # Запускаем синхронный парсинг в фоновой задаче
    background_tasks.add_task(
        run_parser_sync,
        task_id,
        str(request.start_url),
        request.max_pages
    )

    return {
        "task_id": task_id,
        "status": "accepted",
        "message": "Парсинг запущен в фоновом режиме",
        "check_status": f"/tasks/{task_id}/status",
        "get_result": f"/tasks/{task_id}/result"
    }


# Эндпоинт для проверки статуса задачи
@app.get("/tasks/{task_id}/status", summary="Проверить статус задачи")
async def get_task_status(task_id: str):
    """Возвращает текущий статус задачи парсинга."""
    task = tasks_db.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    return {
        "task_id": task_id,
        "status": task["status"],
        "start_url": task.get("start_url")
    }


# Эндпоинт для получения результата
@app.get("/tasks/{task_id}/result", response_model=ParseResponse, summary="Получить результат")
async def get_task_result(task_id: str):
    """Возвращает результаты завершённой задачи парсинга."""
    task = tasks_db.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    if task["status"] == "processing":
        raise HTTPException(status_code=425, detail="Задача ещё выполняется")

    if task["status"] == "failed":
        raise HTTPException(
            status_code=500,
            detail=f"Задача завершилась с ошибкой: {task.get('error')}"
        )

    result = task["result"]
    return ParseResponse(
        url=result["url"],
        emails=result["emails"],
        phones=result["phones"],
        pages_processed=result["pages_processed"],
        status="success"
    )


# Health check эндпоинт
@app.get("/health", summary="Проверка здоровья API")
async def health_check():
    """Проверяет, что API работает корректно."""
    return {"status": "healthy", "service": "contact-parser-api"}


@app.get("/")
async def root():
    """Корневой эндпоинт с ссылкой на документацию."""
    return {
        "message": "Website Contact Parser API",
        "docs": "/docs",
        "redoc": "/redoc"
    }