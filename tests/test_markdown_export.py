"""Тесты экспорта в Markdown."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402
from markdown_export import render_markdown  # noqa: E402

SAMPLE = {
    "original_text": "ИИ понимает мои эмоции",
    "ontology_analysis": {
        "analysis_id": "analysis_test",
        "confidence": 0.85,
        "confusions": [
            {
                "type": "anthropomorphism",
                "confidence": 0.85,
                "matched_text": "ИИ понимает",
                "description": "Приписывание квалиа системе без них",
                "socratic_prompt": "Почему вам важно одобрение машины?",
                "reframing_suggestion": "Модель генерирует текст, коррелирующий с описаниями эмоций.",
                "power_analysis": "Вера в понимающий ИИ легитимирует передачу решений.",
                "vulnerability_type": "тщеславие",
                "rule_id": "anth.builtin.state",
            }
        ],
        "suppressed": [
            {"type": "intentionality", "matched_text": "хочет", "reason": "отрицание: «не»"}
        ],
        "dialogue_prompts": ["Что вы называете пониманием?"],
        "disclaimer": "Это одна интерпретация.",
    },
    "socratic_prompts": ["Что вы называете пониманием?"],
    "power_analysis": {"primary_relation": "system_controls_human", "mechanisms": ["контроль через интерфейс"]},
}


def test_frontmatter_and_sections():
    markdown = render_markdown(SAMPLE, title="Разбор фразы")

    assert markdown.startswith("---")
    assert 'title: "Разбор фразы"' in markdown
    assert "tags:" in markdown
    assert "rules:" in markdown
    assert '  - "anth.builtin.state"' in markdown
    assert "suppressed: 1" in markdown
    assert "### 1. Антропоморфизм — 85%" in markdown
    assert "«ИИ понимает»" in markdown
    assert "`anth.builtin.state`" in markdown
    assert "Снято лингвистическим стражем" in markdown
    assert "Право оспорить" in markdown
    assert "Это одна интерпретация." in markdown
    assert "system_controls_human" in markdown


def test_empty_analysis_is_honest():
    markdown = render_markdown(
        {"original_text": "Модель обучена на данных", "ontology_analysis": {"confusions": []}},
        title="Пусто",
    )

    assert "путаниц четырёх типов не обнаружено" in markdown
    assert "может ошибаться в обе стороны" in markdown


def test_real_analysis_roundtrip():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    result = analyzer.analyze_text("Мы встроили этику в алгоритм через функцию потерь").to_dict()
    markdown = render_markdown(
        {"original_text": result["text"], "ontology_analysis": result},
        title="Встроенная этика",
    )

    assert "Категориальная ошибка" in markdown
    assert "этику" in markdown
    assert "None" not in markdown
    assert result["analysis_id"] in markdown
