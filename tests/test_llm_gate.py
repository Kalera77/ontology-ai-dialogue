"""Гейт LLM: без маркеров психики модель не вызывается."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402
from llm_reviewer import LLMReviewer  # noqa: E402


def _transport(calls):
    def transport(payload):
        calls.append(payload)
        content = json.dumps({"confusions": []})
        return {"choices": [{"message": {"content": content}}]}

    return transport


def test_technical_text_skips_llm():
    calls = []
    reviewer = LLMReviewer(url="http://fake", api_key="x", model="fake", transport=_transport(calls))
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), llm_reviewer=reviewer)

    data = analyzer.analyze_text("Модель обучена на 10 ТБ текста и отвечает за 200 мс").to_dict()

    assert calls == []
    assert data["confusions"] == []
    assert data["llm"] == {}


def test_corporate_text_skips_llm():
    calls = []
    reviewer = LLMReviewer(url="http://fake", api_key="x", model="fake", transport=_transport(calls))
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), llm_reviewer=reviewer)

    data = analyzer.analyze_text("Платформа ранжирует выдачу и определяет повестку").to_dict()

    assert calls == []
    assert data["confusions"] == []


def test_mental_text_still_calls_llm():
    calls = []
    reviewer = LLMReviewer(url="http://fake", api_key="x", model="fake", transport=_transport(calls))
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), llm_reviewer=reviewer)

    analyzer.analyze_text("Модель шепчет про этику").to_dict()

    assert calls, "текст с психическим глаголом должен доходить до LLM"
