from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import func
import os
from dotenv import load_dotenv

load_dotenv()

Base = declarative_base()


class ParseTask(Base):
    __tablename__ = "parse_tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(255), unique=True, index=True)
    start_url = Column(String(1000), nullable=False)
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    emails = Column(JSON, default=list)
    phones = Column(JSON, default=list)
    pages_processed = Column(Integer, default=0)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "start_url": self.start_url,
            "status": self.status,
            "emails": self.emails or [],
            "phones": self.phones or [],
            "pages_processed": self.pages_processed,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }


# Создание движка
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://parser_user:changeme123@localhost/contact_parser")
engine = create_engine(DATABASE_URL)

# Создание фабрики сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Функция создания таблиц
def create_tables():
    Base.metadata.create_all(bind=engine)
