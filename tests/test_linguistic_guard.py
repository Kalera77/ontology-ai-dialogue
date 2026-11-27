"""Тесты лингвистического слоя: отрицания снимают путаницу, оговорки — понижают уверенность."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402
from linguistic_guard import check  # noqa: E402

NEGATED_PHRASES = [
    "ИИ не понимает мои эмоции",
    "Нельзя сказать, что модель хочет помочь",
    "Модель не боится ошибиться",
    "В отличие от человека, модель не испытывает страха",
]


@pytest.fixture(scope="module")
def analyzer():
    return OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)


@pytest.mark.parametrize("phrase", NEGATED_PHRASES)
def test_negation_removes_confusion(analyzer, phrase):
    data = analyzer.analyze_text(phrase).to_dict()

    assert data["confusions"] == [], f"отрицание не снято: {phrase}"
    assert data["suppressed"], "снятая путаница должна быть видна в suppressed"
    assert data["suppressed"][0]["reason"].startswith("отрицание")


def test_softener_does_not_remove(analyzer):
    data = analyzer.analyze_text("ИИ не просто понимает, а осознаёт эмоции").to_dict()

    assert [c["type"] for c in data["confusions"]] == ["anthropomorphism"]
    assert data["suppressed"] == []


def test_hedge_lowers_confidence(analyzer):
    data = analyzer.analyze_text("Алгоритм как будто понимает контекст").to_dict()

    assert len(data["confusions"]) == 1
    confusion = data["confusions"][0]
    assert confusion["confidence"] < 0.75
    assert confusion["rule_id"].endswith(".hedged")
    assert "Осторожная" in confusion["description"]


def test_guard_direct_negation():
    verdict = check("Модель не боится ошибиться", "Модель не боится")
    assert verdict.negated is True
    assert verdict.marker


def test_guard_direct_hedge():
    verdict = check("Алгоритм якобы понимает", "Алгоритм якобы понимает")
    assert verdict.hedged is True


def test_guard_no_false_trigger_on_positive():
    assert check("ИИ понимает эмоции", "ИИ понимает").negated is False


def test_guard_does_not_fire_on_negated_noun():
    # «неё» — не отрицание
    verdict = check("У неё есть модель", "модель")
    assert verdict.negated is False


ATTRIBUTED_PHRASES = [
    "По словам разработчиков, ИИ понимает эмоции пользователей",
    "В статье утверждается, что модель хочет помочь человеку",
    "ИИ понимает эмоции, пишет автор",
]


@pytest.mark.parametrize("phrase", ATTRIBUTED_PHRASES)
def test_attribution_is_marked(analyzer, phrase):
    data = analyzer.analyze_text(phrase).to_dict()

    assert data["confusions"], "чужая формулировка остаётся путаницей в дискурсе"
    confusion = data["confusions"][0]
    assert confusion["rule_id"].endswith(".attributed")
    assert confusion["confidence"] < 0.8
    assert "атрибуция" in confusion["description"]


def test_quote_is_marked(analyzer):
    data = analyzer.analyze_text("«ИИ понимает эмоции»").to_dict()

    confusion = data["confusions"][0]
    assert confusion["rule_id"].endswith(".quoted")
    assert "кавыч" in confusion["description"].lower()


def test_negation_wins_over_attribution(analyzer):
    data = analyzer.analyze_text("По словам автора, ИИ не понимает эмоции").to_dict()

    assert data["confusions"] == []
    assert data["suppressed"]
    assert data["suppressed"][0]["reason"].startswith("отрицание")