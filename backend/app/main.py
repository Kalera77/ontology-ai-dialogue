#!/usr/bin/env python3
"""
main.py — FastAPI-обёртка «Прагматичного зануды».

CLI-логика живёт в cli.py. Здесь — только HTTP-слой и гарантии
4 принципов Нового гуманизма на уровне контракта API.

Запуск:
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"""
from pathlib import Path
from typing import Any, Dict, List, Optional
import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .cli import PragmaticPedant
from . import metrics_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("api")

# ---------------------------------------------------------------------------
# Инициализация системы (один раз при старте воркера)
# ---------------------------------------------------------------------------
_DEFAULT_ONTOLOGY = str(Path(__file__).resolve().parents[2] / "ontology")
ONTOLOGY_PATH = os.getenv("ONTOLOGY_PATH", _DEFAULT_ONTOLOGY)

try:
    system = PragmaticPedant(
        ontology_path=ONTOLOGY_PATH,
        enable_power_analysis=True,
        enable_validation=True,
        enable_scraping=False,
    )
    logger.info("✓ PragmaticPedant инициализирован (ontology=%s)", ONTOLOGY_PATH)
except Exception as e:
    logger.error("❌ Не удалось инициализировать PragmaticPedant: %s", e)
    system = None


# ---------------------------------------------------------------------------
# FastAPI-приложение
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Прагматичный зануда",
    description=(
        "Онтологический анализатор дискуссий об ИИ. "
        "Воплощение философии «Непостижимость как дар» в код. "
        "Уверенность всегда < 0.95, право на несогласие встроено в каждый ответ."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Pydantic-схемы
# ---------------------------------------------------------------------------
class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10_000, description="Текст для онтологического анализа")
    run_validation: bool = Field(True, description="Запускать ли экспертную валидацию")


class DisagreeRequest(BaseModel):
    analysis_id: str = Field(..., description="ID анализа, с которым не согласны")
    reason: str = Field("", max_length=5_000, description="Почему вы не согласны")
    alternative: str = Field("", max_length=5_000, description="Ваша альтернативная интерпретация")


# ---------------------------------------------------------------------------
# Эндпоинты
# ---------------------------------------------------------------------------
@app.get("/health")
async def health() -> Dict[str, Any]:
    """Проверка состояния: гарантирует онтологическую скромность в ответе."""
    return {
        "status": "ok" if system is not None else "degraded",
        "version": "1.0.0",
        "philosophical_basis": "Непостижимость как дар (В. Калинин)",
        "components": {
            "ontology_analyzer": "active" if system else "inactive",
            "power_relations_analyzer": "active" if system and system.power_analyzer else "inactive",
            "validator": "active" if system and system.validator else "inactive",
            "scraper": "active" if system and system.scraper else "inactive",
            # псевдонимы для фронтенда
            "analyzer": "active" if system and system.analyzer else "inactive",
            "power_analyzer": "active" if system and system.power_analyzer else "inactive",
            "dialogue_engine": "inactive",
        },
        "humility_marker": (
            "Этот health-check — одна интерпретация состояния системы. "
            "Непостижимость между уровнями остаётся условием свободы."
        ),
    }


@app.post("/api/v1/analyze-text")
async def analyze_text(req: AnalyzeRequest) -> Dict[str, Any]:
    """
    Онтологический анализ текста.

    Гарантии контракта:
    • `confidence < 0.95` (онтологическая скромность)
    • `can_disagree: true` и `disagreement_path` (стратегическая автономия)
    • `socratic_prompts` (позиция архитектора)
    • `validation.issues_found` (экзистенциальная ставка)
    """
    if system is None:
        raise HTTPException(status_code=503, detail="Analyzer is not initialized")
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Empty text")
    try:
        result = await system.analyze_text(req.text, validate=req.run_validation)
        metrics_store.record_analysis(result)
        return result
    except Exception as e:
        logger.exception("analyze-text failed")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/disagree")
async def disagree(req: DisagreeRequest) -> Dict[str, Any]:
    """
    Приём несогласия. Реализует стратегическую автономию.

    Система не спорит — она принимает обратную связь и (в будущем)
    обновляет онтологию через экзистенциальную ставку.
    """
    logger.info("Disagreement for %s: %s", req.analysis_id, req.reason[:80])
    metrics_store.record_disagreement(req.analysis_id, req.reason, req.alternative)
    return {
        "status": "accepted",
        "analysis_id": req.analysis_id,
        "message": (
            "Спасибо за ваше несогласие. Это не ошибка, а необходимая часть "
            "философского диалога. Ваша альтернативная интерпретация будет "
            "учтена при следующем пересмотре онтологии."
        ),
        "received": {
            "reason_length": len(req.reason),
            "alternative_length": len(req.alternative),
        },
        "humility_marker": (
            "Система признаёт: возможно, она ошиблась. "
            "Непостижимость — условие свободы, а не недостаток познания."
        ),
    }


@app.get("/api/v1/metrics")
async def metrics() -> Dict[str, Any]:
    """Реальные метрики из локального хранилища (SQLite)."""
    return metrics_store.snapshot()


@app.get("/")
async def root() -> Dict[str, str]:
    return {
        "name": "Прагматичный зануда",
        "docs": "/docs",
        "health": "/health",
        "humility_marker": "Непостижимость между уровнями — условие свободы.",
    }