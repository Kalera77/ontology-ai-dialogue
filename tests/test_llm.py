"""Тесты LLM-слоя: выключен по умолчанию, помечает свой вклад, не ломает анализ."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402
from llm_reviewer import LLMReviewer  # noqa: E402


def make_transport(payload_confusions, calls=None):
    """Фейковый транспорт вместо сети: возвращает заданный JSON."""

    def transport(payload):
        if calls is not None:
            calls.append(payload)
        content = json.dumps({"confusions": payload_confusions}, ensure_ascii=False)
        return {"choices": [{"message": {"content": content}}]}

    return transport


def test_reviewer_disabled_without_env(monkeypatch):
    monkeypatch.delenv("ONTOLOGY_LLM_URL", raising=False)
    monkeypatch.delenv("ONTOLOGY_LLM_KEY", raising=False)

    assert LLMReviewer().enabled is False
    assert OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False).llm_reviewer is None


def test_llm_candidate_is_marked_and_bounded():
    reviewer = LLMReviewer(
        url="http://fake",
        api_key="test",
        model="fake-1",
        transport=make_transport(
            [
                {
                    "type": "anthropomorphism",
                    "quote": "Модель шепчет про ценности",
                    "reason": "приписан внутренний голос",
                    "confidence": 0.99,
                }
            ]
        ),
    )
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), llm_reviewer=reviewer)

    data = analyzer.analyze_text("Модель шепчет про ценности").to_dict()

    assert data["llm"]["used"] is True
    assert data["llm"]["accepted"] == 1
    confusion = data["confusions"][0]
    assert confusion["rule_id"] == "llm.fake-1"
    assert confusion["confidence"] <= 0.75
    assert "LLM" in confusion["description"]
    assert confusion["matched_text"] == "Модель шепчет про ценности"


def test_llm_not_called_when_rules_confident():
    calls = []
    reviewer = LLMReviewer(
        url="http://fake",
        api_key="test",
        model="fake-1",
        transport=make_transport([], calls=calls),
    )
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), llm_reviewer=reviewer)

    analyzer.analyze_text("Мы встроили этику в алгоритм через функцию потерь")

    assert calls == [], "при уверенном правиле LLM не должна вызываться"


def test_invalid_llm_types_are_dropped():
    reviewer = LLMReviewer(
        url="http://fake",
        api_key="test",
        model="fake-1",
        transport=make_transport(
            [
                {"type": "hallucination", "quote": "что-то", "reason": "не наш тип", "confidence": 0.5},
                {"type": "emergence", "quote": "сознание возникнет само", "reason": "порог", "confidence": 0.6},
            ]
        ),
    )
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), llm_reviewer=reviewer)

    data = analyzer.analyze_text("Модель тихо шепчет про ценности").to_dict()

    types = [c["type"] for c in data["confusions"]]
    assert "hallucination" not in types
    assert "emergence" in types


def test_llm_failure_does_not_break_analysis():
    def broken(payload):
        raise RuntimeError("сеть недоступна")

    reviewer = LLMReviewer(url="http://fake", api_key="test", model="fake-1", transport=broken)
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), llm_reviewer=reviewer)

    data = analyzer.analyze_text("Модель шепчет про ценности").to_dict()

    assert data["confusions"] == []
    assert data["llm"] == {}
