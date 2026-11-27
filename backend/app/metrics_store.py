"""Хранилище результатов анализа и несогласий (SQLite, без внешних сервисов).

Нужно, чтобы /api/v1/metrics отдавал реальные цифры, а несогласия не терялись,
но при этом не требовать Postgres/Redis для локального запуска.
"""
import json
import os
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.getenv("ONTOLOGY_DB_PATH", str(_PROJECT_ROOT / "data" / "analyses.sqlite3")))

_lock = threading.Lock()


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.execute(
        """CREATE TABLE IF NOT EXISTS analyses (
               analysis_id TEXT PRIMARY KEY,
               created_at TEXT NOT NULL,
               text_length INTEGER NOT NULL,
               confusions INTEGER NOT NULL,
               confusion_types TEXT NOT NULL,
               confidence REAL NOT NULL
           )"""
    )
    con.execute(
        """CREATE TABLE IF NOT EXISTS disagreements (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               analysis_id TEXT,
               reason TEXT,
               alternative TEXT,
               created_at TEXT NOT NULL
           )"""
    )
    return con


def record_analysis(result: dict) -> None:
    """Сохраняет факт анализа. Ошибки записи не должны ломать ответ API."""
    try:
        ontology = (result or {}).get("ontology_analysis") or {}
        analysis_id = ontology.get("analysis_id") or (result or {}).get("analysis_id")
        if not analysis_id:
            return
        confusions = ontology.get("confusions") or []
        types = sorted({c.get("type", "unknown") for c in confusions if isinstance(c, dict)})
        text = (result or {}).get("original_text") or ""
        with _lock, _connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO analyses "
                "(analysis_id, created_at, text_length, confusions, confusion_types, confidence) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    analysis_id,
                    datetime.now(timezone.utc).isoformat(),
                    len(text),
                    len(confusions),
                    json.dumps(types, ensure_ascii=False),
                    float(ontology.get("confidence") or 0.0),
                ),
            )
    except Exception:  # pragma: no cover - защита от сбоев БД
        pass


def record_disagreement(analysis_id: str, reason: str, alternative: str) -> None:
    try:
        with _lock, _connect() as con:
            con.execute(
                "INSERT INTO disagreements (analysis_id, reason, alternative, created_at) "
                "VALUES (?, ?, ?, ?)",
                (analysis_id, reason, alternative, datetime.now(timezone.utc).isoformat()),
            )
    except Exception:  # pragma: no cover
        pass


def snapshot() -> dict:
    """Агрегированные метрики для /api/v1/metrics."""
    try:
        with _lock, _connect() as con:
            total, confusions = con.execute(
                "SELECT COUNT(*), COALESCE(SUM(confusions), 0) FROM analyses"
            ).fetchone()
            disagreements = con.execute("SELECT COUNT(*) FROM disagreements").fetchone()[0]
            rows = con.execute("SELECT confusion_types FROM analyses").fetchall()
            by_type = {}
            for (raw,) in rows:
                try:
                    for t in json.loads(raw or "[]"):
                        by_type[t] = by_type.get(t, 0) + 1
                except json.JSONDecodeError:
                    continue
        return {
            "status": "ok",
            "metrics": {
                "total_analyses": total,
                "confusions_found": confusions,
                "disagreements": disagreements,
                "by_type": dict(sorted(by_type.items(), key=lambda kv: -kv[1])),
            },
            "source": str(DB_PATH),
        }
    except Exception:
        return {
            "status": "degraded",
            "metrics": {"total_analyses": 0, "confusions_found": 0, "disagreements": 0, "by_type": {}},
            "source": str(DB_PATH),
        }
