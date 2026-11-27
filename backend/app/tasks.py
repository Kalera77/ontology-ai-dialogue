"""Celery-задачи. Пока заглушка, чтобы worker стартовал."""
import os
from celery import Celery

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery("tasks", broker=REDIS_URL, backend=REDIS_URL)


@celery_app.task
def ping() -> str:
    return "pong"


@celery_app.task
def revalidate_analysis(analysis_id: str) -> dict:
    """Пере-валидация сохранённого анализа (заглушка)."""
    return {"analysis_id": analysis_id, "status": "queued"}