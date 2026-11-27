"""Внешний тест на полноту: цитаты из колонок и интервью."""
import sys
from pathlib import Path

import pytest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402

QUOTES = ROOT / "tests" / "fixtures" / "quotes_external_2026-11-27.yaml"

pytestmark = pytest.mark.skipif(not QUOTES.exists(), reason="корпус не публикуется")


def test_quote_corpus_exists():
    items = yaml.safe_load(QUOTES.read_text(encoding="utf-8"))
    assert len(items) >= 20
    assert sum(1 for item in items if item["expected"]) >= 3
    assert all(item["url"].startswith("http") for item in items)


def test_quote_recall():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    items = yaml.safe_load(QUOTES.read_text(encoding="utf-8"))

    positives = [item for item in items if item.get("must_catch") and item["expected"]]
    caught = 0
    for item in positives:
        data = analyzer.analyze_text(item["text"]).to_dict()
        predicted = {c["type"] for c in data["confusions"]}
        if predicted & set(item["expected"]):
            caught += 1

    assert caught / len(positives) >= 0.75, f"поймано {caught} из {len(positives)}"


def test_quote_precision():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    items = yaml.safe_load(QUOTES.read_text(encoding="utf-8"))

    false_positives = []
    for item in items:
        if item["expected"]:
            continue
        data = analyzer.analyze_text(item["text"]).to_dict()
        if data["confusions"]:
            false_positives.append((item["text"][:60], [c["type"] for c in data["confusions"]]))

    assert len(false_positives) <= 1, f"шум на цитатах: {false_positives}"
