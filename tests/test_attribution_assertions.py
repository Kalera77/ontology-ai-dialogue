"""Проверка атрибуции на утверждениях, а не только на критике.

Атрибуция — это чужая формулировка: путаница остаётся в дискурсе, но
помечается `.attributed`, чтобы читатель видел, чья это мысль. Отрицание
в чужой речи снимает путаницу.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402

RU_ATTRIBUTED = [
    "По словам разработчиков, ИИ понимает эмоции пользователей",
    "Разработчики утверждают, что модель хочет помочь человеку",
    "«Нейросеть понимает эмоции», — пишет автор",
]
EN_ATTRIBUTED = [
    "According to the developers, the AI understands emotions",
    "The developers say the model wants to help people",
]


@pytest.fixture(scope="module")
def analyzer():
    return OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)


@pytest.mark.parametrize("phrase", RU_ATTRIBUTED + EN_ATTRIBUTED)
def test_attributed_assertion_is_kept_and_marked(analyzer, phrase):
    data = analyzer.analyze_text(phrase).to_dict()

    assert data["confusions"], f"утверждение потерялось: {phrase}"
    assert any(c["rule_id"].endswith(".attributed") for c in data["confusions"]), (
        f"нет пометки атрибуции: {[(c['rule_id'], c['type']) for c in data['confusions']]}"
    )
    marked = [c for c in data["confusions"] if c["rule_id"].endswith(".attributed")]
    assert all(c["confidence"] <= 0.85 for c in marked)
    assert any("атрибуция" in c["description"] for c in marked)


@pytest.mark.parametrize(
    "phrase",
    [
        "По словам автора, ИИ не понимает эмоции",
        "The author says the AI does not understand emotions",
    ],
)
def test_negated_attribution_is_suppressed(analyzer, phrase):
    data = analyzer.analyze_text(phrase).to_dict()

    assert data["confusions"] == [], f"отрицание не снято: {phrase}"
    assert data["suppressed"], "снятие должно быть видно"
    assert data["suppressed"][0]["reason"].startswith("отрицание")


def test_plain_assertion_is_not_marked(analyzer):
    data = analyzer.analyze_text("ИИ понимает эмоции").to_dict()

    assert data["confusions"]
    assert all(not c["rule_id"].endswith(".attributed") for c in data["confusions"])
