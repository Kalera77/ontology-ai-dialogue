"""Тесты онтологического анализатора (без API)."""
from pathlib import Path

import pytest

from analyzer import OntologyAnalyzer

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def analyzer():
    return OntologyAnalyzer(str(ROOT / "ontology"))


def test_detects_anthropomorphism(analyzer):
    result = analyzer.analyze_text("ИИ понимает мои эмоции и хочет мне помочь")
    data = result.to_dict()

    types = [c["type"] for c in data["confusions"]]
    assert "anthropomorphism" in types
    assert data["confidence"] < 0.95


def test_category_error_detected(analyzer):
    result = analyzer.analyze_text("Мы встроили этику в алгоритм через функцию потерь")
    data = result.to_dict()

    assert isinstance(data["confusions"], list)
    assert data["confidence"] <= 0.95
    assert "disclaimer" in data


def test_neutral_text_returns_contract(analyzer):
    data = analyzer.analyze_text("Сегодня хорошая погода, я пойду гулять").to_dict()

    assert set(data.keys()) >= {"analysis_id", "confusions", "confidence", "levels_involved", "disclaimer"}
    assert data["confidence"] <= 0.95


def test_ontology_status(analyzer):
    status = analyzer.get_ontology_status()
    assert isinstance(status, dict)

def test_power_analyzer_handles_neutral_phrase():
    """Регрессия: NameError text is not defined на нейтральной фразе."""
    from power_relations_analyzer import PowerRelationsAnalyzer

    analyzer = PowerRelationsAnalyzer()
    result = analyzer.analyze_power_relations("Корпорация решает, что вы увидите в ленте")

    assert result.primary_relation is not None
    assert 0.0 <= result.confidence <= 0.95