"""
Настройка подключения к базе данных и сессий
Для онтологического анализатора дискуссий об ИИ

Версия: 1.0 | Последнее обновление: 2026-02-01
Автор: Валерий Калинин
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Получаем URL базы данных из переменных окружения
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    # Значение по умолчанию для разработки
    DATABASE_URL = "postgresql://ontology_user:password@localhost:5432/ontology_analyzer_dev"

# Создаём движок базы данных
engine = create_engine(
    DATABASE_URL,
    pool_size=5,              # Количество соединений в пуле
    max_overflow=10,          # Максимальное количество соединений сверх pool_size
    pool_timeout=30,          # Таймаут ожидания соединения из пула
    pool_recycle=1800,        # Пересоздавать соединения каждые 30 минут
    echo=os.getenv("SQL_ECHO", "False").lower() == "true"  # Логирование SQL запросов
)

# Создаём фабрику сессий
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Базовый класс для моделей
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Зависимость для FastAPI, предоставляющая сессию БД
    Использование: db = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Создаёт все таблицы в базе данных"""
    from ontology_models import Base
    Base.metadata.create_all(bind=engine)


def drop_tables():
    """Удаляет все таблицы из базы данных"""
    from ontology_models import Base
    Base.metadata.drop_all(bind=engine)


class DatabaseManager:
    """Менеджер для работы с базой данных"""
    
    @staticmethod
    def get_session() -> Session:
        """Возвращает новую сессию БД"""
        return SessionLocal()
    
    @staticmethod
    def execute_raw_sql(query: str, params: dict = None):
        """Выполняет raw SQL запрос"""
        session = SessionLocal()
        try:
            result = session.execute(query, params or {})
            session.commit()
            return result
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    @staticmethod
    def health_check() -> bool:
        """Проверка доступности базы данных"""
        try:
            session = SessionLocal()
            session.execute("SELECT 1")
            session.close()
            return True
        except Exception:
            return False
    
    @staticmethod
    def get_statistics():
        """Возвращает статистику базы данных"""
        session = SessionLocal()
        try:
            from ontology_models import (
                TextAnalysis, DetectedConfusion, Disagreement, 
                UserFeedback, AcademicPaper, CaseStudy
            )
            
            stats = {
                "total_analyses": session.query(TextAnalysis).count(),
                "total_confusions": session.query(DetectedConfusion).count(),
                "total_disagreements": session.query(Disagreement).count(),
                "total_feedback": session.query(UserFeedback).count(),
                "total_academic_papers": session.query(AcademicPaper).count(),
                "total_case_studies": session.query(CaseStudy).count(),
                "database_status": "healthy" if DatabaseManager.health_check() else "unhealthy"
            }
            
            return stats
        finally:
            session.close()