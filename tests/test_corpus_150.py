"""Корпус 150+ и LLM-прогон: структурные проверки."""
import sys
from pathlib import Path

import pytest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402
from llm_run import reviewer_from_env, run  # noqa: E402

CORPUS = ROOT / "tests" / "fixtures" / "quotes_external_150_2026-11-27.yaml"

pytestmark = pytest.mark.skipif(not CORPUS.exists(), reason="корпус не публикуется")


def test_corpus_has_150_items_and_two_languages():
    items = yaml.safe_load(CORPUS.read_text(encoding="utf-8"))
    assert len(items) >= 150
    assert {item["lang"] for item in items} == {"ru", "en"}
    assert sum(1 for item in items if item.get("label_method") == "auto") >= 50


def test_corpus_recall_and_precision():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    items = yaml.safe_load(CORPUS.read_text(encoding="utf-8"))
    positives = [item for item in items if item.get("must_catch") and item["expected"]]
    caught = 0
    false_positives = 0
    for item in items:
        predicted = {c.confusion_type.value for c in analyzer.analyze_text(item["text"]).confusions}
        if item.get("must_catch") and item["expected"] and predicted & set(item["expected"]):
            caught += 1
        if not item["expected"] and predicted:
            false_positives += 1

    assert caught / len(positives) >= 0.8
    assert false_positives <= 3


def test_llm_dry_run_works_without_key(tmp_path, monkeypatch):
    monkeypatch.delenv("ONTOLOGY_LLM_URL", raising=False)
    monkeypatch.delenv("ONTOLOGY_LLM_KEY", raising=False)
    assert reviewer_from_env(live=False) is not None
    assert run(live=False, limit=5, out_dir=tmp_path) == 0


def test_llm_live_refuses_without_key(monkeypatch):
    monkeypatch.delenv("ONTOLOGY_LLM_URL", raising=False)
    monkeypatch.delenv("ONTOLOGY_LLM_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_BASE_URL", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    import llm_run

    monkeypatch.setattr(llm_run, "_ollama_model", lambda: None)
    assert llm_run.reviewer_from_env(live=True) is None
