"""Тесты прозрачности: в результате — фраза из текста, а не регулярка; видно правило."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402

DATASET = ROOT / "tests" / "fixtures" / "phrases.yaml"


def test_matched_text_is_real_fragment():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"))
    phrases = yaml.safe_load(DATASET.read_text(encoding="utf-8"))

    checked = 0
    for item in phrases:
        result = analyzer.analyze_text(item["text"]).to_dict()
        for confusion in result["confusions"]:
            fragment = confusion["matched_text"]
            assert fragment, "matched_text не должен быть пустым"
            assert "(?:" not in fragment, f"в matched_text попала регулярка: {fragment}"
            assert fragment.lower() in item["text"].lower(), (
                f"фрагмент не из текста: {fragment!r}"
            )
            assert confusion["rule_id"], "должно быть видно, какое правило сработало"
            checked += 1

    assert checked >= 10, "на наборе должно быть достаточно срабатываний"


def test_rule_id_present_in_api_contract():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"))
    data = analyzer.analyze_text("ИИ понимает мои эмоции").to_dict()

    assert data["confusions"], "ожидалось хотя бы одно срабатывание"
    for confusion in data["confusions"]:
        assert "rule_id" in confusion
        assert confusion["confidence"] < 0.95


def test_llm_meta_absent_when_disabled():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    data = analyzer.analyze_text("ИИ понимает мои эмоции").to_dict()

    assert data["llm"] == {}
