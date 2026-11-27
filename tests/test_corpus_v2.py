"""Корпус v2: жанры и честные пороги после вычитки."""
import sys
from pathlib import Path

import pytest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402

CORPUS = ROOT / "tests" / "fixtures" / "quotes_external_v2_2026-11-27.yaml"

pytestmark = pytest.mark.skipif(not CORPUS.exists(), reason="корпус не публикуется")


def test_v2_has_genres_and_manual_labels():
    items = yaml.safe_load(CORPUS.read_text(encoding="utf-8"))
    assert len(items) >= 160
    assert sum(1 for item in items if item["expected"]) >= 20
    assert {item.get("genre") for item in items} >= {"column", "marketing", "science"}
    assert all(item.get("label_method") == "manual" for item in items)


def test_v2_recall_and_precision_after_audit():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    items = yaml.safe_load(CORPUS.read_text(encoding="utf-8"))
    tp = fp = fn = 0
    for item in items:
        predicted = {c.confusion_type.value for c in analyzer.analyze_text(item["text"]).confusions}
        expected = set(item.get("expected") or [])
        tp += len(expected & predicted)
        fp += len(predicted - expected)
        fn += len(expected - predicted)

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    assert precision >= 0.85, precision
    assert recall >= 0.7, recall
