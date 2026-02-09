from .celery_app import celery_app
from .parser import WebsiteContactParser
from .models import ParseTask, engine
from sqlalchemy.orm import sessionmaker
import logging
from datetime import datetime, timedelta

SessionLocal = sessionmaker(bind=engine)
logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="parse_website_task")
def parse_website_task(self, start_url: str, max_pages: int = 50):
    """Основная задача парсинга"""
    task_id = self.request.id

    # Обновляем статус в БД
    db = SessionLocal()
    try:
        task_record = ParseTask(
            task_id=task_id,
            start_url=start_url,
            status="processing"
        )
        db.add(task_record)
        db.commit()

        # Запускаем парсер
        parser = WebsiteContactParser(max_pages=max_pages)
        result = parser.parse(start_url)

        # Обновляем результат
        task_record.status = "completed"
        task_record.emails = result.get("emails", [])
        task_record.phones = result.get("phones", [])
        task_record.pages_processed = len(parser.visited_urls)
        task_record.completed_at = datetime.utcnow()

        db.commit()

        return {
            "task_id": task_id,
            "status": "completed",
            "result": result,
            "pages_processed": len(parser.visited_urls)
        }

    except Exception as e:
        logger.error(f"Task {task_id} failed: {e}")
        if db.is_active:
            task_record.status = "failed"
            task_record.error_message = str(e)
            db.commit()
        raise

    finally:
        db.close()


@celery_app.task(name="cleanup_old_tasks")
def cleanup_old_tasks():
    """Очистка старых задач (старше 30 дней)"""
    db = SessionLocal()
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        deleted = db.query(ParseTask).filter(
            ParseTask.created_at < cutoff_date
        ).delete()
        db.commit()
        logger.info(f"Cleaned up {deleted} old tasks")
        return {"cleaned": deleted}
    finally:
        db.close()