"""Внешний тест на реальных новостях: анализатор не должен шуметь на описаниях событий."""
import sys
from pathlib import Path

import pytest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402

NEWS = ROOT / "tests" / "fixtures" / "news_external_2026-11-27.yaml"

pytestmark = pytest.mark.skipif(not NEWS.exists(), reason="корпус не публикуется")


def test_external_news_corpus_exists():
    items = yaml.safe_load(NEWS.read_text(encoding="utf-8"))
    assert len(items) >= 25
    assert all(item["origin"].startswith("news:") for item in items)


def test_external_news_false_positives():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    items = yaml.safe_load(NEWS.read_text(encoding="utf-8"))

    flagged = []
    for item in items:
        data = analyzer.analyze_text(item["text"]).to_dict()
        if data["confusions"]:
            flagged.append((item["text"][:70], [c["type"] for c in data["confusions"]]))

    assert len(flagged) <= 1, f"шум на новостях: {flagged}"


def test_external_news_power_layer_does_not_crash():
    from power_relations_analyzer import PowerRelationsAnalyzer

    analyzer = PowerRelationsAnalyzer()
    items = yaml.safe_load(NEWS.read_text(encoding="utf-8"))

    for item in items[:10]:
        result = analyzer.analyze_power_relations(item["text"])
        assert result.primary_relation is not None
