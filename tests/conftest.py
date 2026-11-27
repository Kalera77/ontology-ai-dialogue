"""Общая настройка тестов: пути импорта и временные файлы БД/логов."""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_TMP = Path(tempfile.mkdtemp(prefix="ontology_test_"))

os.environ["ONTOLOGY_DB_PATH"] = str(_TMP / "analyses.sqlite3")
os.environ["ONTOLOGY_LOG_PATH"] = str(_TMP / "test.log")
os.environ["ONTOLOGY_LOG_LEVEL"] = "WARNING"

for _path in (str(ROOT), str(ROOT / "tools"), str(ROOT / "backend")):
    if _path not in sys.path:
        sys.path.insert(0, _path)
