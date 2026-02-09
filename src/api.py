from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv
from .tasks import parse_website_task
from .models import ParseTask, SessionLocal, create_tables
from .parser import WebsiteContactParser, logger

load_dotenv()

# Создание таблиц при запуске
create_tables()

app = FastAPI(
    title="Website Contact Parser API",
    description="Production-ready API с Celery, PostgreSQL и Docker",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# Dependency для получения сессии БД
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class ParseRequest(BaseModel):
    start_url: HttpUrl
    max_pages: Optional[int] = 50


class TZParseResponse(BaseModel):
    """Модель ответа ТОЧНО соответствующая тестовому заданию"""
    url: str
    emails: List[str] = []
    phones: List[str] = []


class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str
    check_status: str
    get_result: str


@app.post("/parse-sync/", response_model=TZParseResponse, summary="Синхронный парсинг (соответствует ТЗ)")
async def parse_website_sync(request: ParseRequest) -> TZParseResponse:
    """
    СИНХРОННЫЙ парсинг сайта. ТОЧНО соответствует тестовому заданию.
    - Принимает start_url
    - Синхронно обходит сайт
    - Возвращает объект ровно в формате ТЗ: {"url": str, "emails": list[str], "phones": list[str]}
    - Ничего лишнего, только указанные поля
    """
    try:
        # Создаем парсер с настройками из .env
        parser = WebsiteContactParser(
            max_pages=request.max_pages,
            request_delay=float(os.getenv('REQUEST_DELAY', 0.5)),
            timeout=int(os.getenv('REQUEST_TIMEOUT', 15))
        )

        # Синхронный запуск парсера
        result = parser.parse(str(request.start_url))

        # Возвращаем ТОЧНО в формате ТЗ
        return TZParseResponse(
            url=result["url"],
            emails=result["emails"],
            phones=result["phones"]
        )

    except Exception as e:
        logger.error(f"Sync parsing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/parse", response_model=TaskResponse)
async def parse_website(request: ParseRequest, db: Session = Depends(get_db)):
    """Запуск парсинга через Celery"""
    # Создаем запись в БД
    task_record = ParseTask(
        start_url=str(request.start_url),
        status="pending"
    )
    db.add(task_record)
    db.commit()
    db.refresh(task_record)

    # Запускаем Celery задачу
    celery_task = parse_website_task.delay(
        start_url=str(request.start_url),
        max_pages=request.max_pages
    )

    # Обновляем task_id
    task_record.task_id = celery_task.id
    db.commit()

    return TaskResponse(
        task_id=celery_task.id,
        status="accepted",
        message="Задача парсинга поставлена в очередь",
        check_status=f"/tasks/{celery_task.id}/status",
        get_result=f"/tasks/{celery_task.id}"
    )


@app.get("/tasks/{task_id}")
async def get_task_result(task_id: str, db: Session = Depends(get_db)):
    """Получение результата задачи"""
    task = db.query(ParseTask).filter(ParseTask.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    return task.to_dict()


@app.get("/tasks/{task_id}/status")
async def get_task_status(task_id: str, db: Session = Depends(get_db)):
    """Статус задачи"""
    task = db.query(ParseTask).filter(ParseTask.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    return {"task_id": task_id, "status": task.status}


@app.get("/tasks")
async def list_tasks(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """Список всех задач"""
    tasks = db.query(ParseTask).order_by(ParseTask.created_at.desc()).offset(skip).limit(limit).all()
    return [task.to_dict() for task in tasks]


@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """Проверка здоровья всех компонентов"""
    try:
        # Проверка БД
        db.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    return {
        "api": "healthy",
        "database": db_status,
        "celery": "check_flower",  # Нужна проверка через Flower
        "redis": "assumed_healthy"  # В production добавить проверку
    }
