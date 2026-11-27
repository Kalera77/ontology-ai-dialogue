"""Внешний корпус из 60+ цитат: полнота и точность отдельно по языкам."""
import sys
from pathlib import Path

import pytest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402

CORPUS = ROOT / "tests" / "fixtures" / "quotes_external_big_2026-11-27.yaml"

pytestmark = pytest.mark.skipif(not CORPUS.exists(), reason="корпус не публикуется")


def _metrics(lang=None):
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    items = yaml.safe_load(CORPUS.read_text(encoding="utf-8"))
    if lang:
        items = [item for item in items if item.get("lang") == lang]

    positives = [item for item in items if item.get("must_catch") and item["expected"]]
    caught = 0
    false_positives = []
    for item in items:
        data = analyzer.analyze_text(item["text"]).to_dict()
        predicted = {c["type"] for c in data["confusions"]}
        if item.get("must_catch") and item["expected"] and predicted & set(item["expected"]):
            caught += 1
        if not item["expected"] and predicted and not item.get("expected_power"):
            false_positives.append(item["note"])
    return {
        "total": len(items),
        "positives": len(positives),
        "caught": caught,
        "false_positives": false_positives,
    }


def test_corpus_size():
    items = yaml.safe_load(CORPUS.read_text(encoding="utf-8"))
    assert len(items) >= 60
    assert {item["lang"] for item in items} == {"ru", "en"}


def test_russian_recall():
    metrics = _metrics("ru")
    assert metrics["caught"] / max(1, metrics["positives"]) >= 0.75, metrics


def test_english_recall():
    metrics = _metrics("en")
    assert metrics["caught"] / max(1, metrics["positives"]) >= 0.75, metrics


def test_precision_ru():
    assert len(_metrics("ru")["false_positives"]) <= 2, _metrics("ru")


def test_precision_en():
    assert len(_metrics("en")["false_positives"]) <= 2, _metrics("en")
