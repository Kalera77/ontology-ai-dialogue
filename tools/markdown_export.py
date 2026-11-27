"""Экспорт онтологического разбора в Markdown для книги и Obsidian.

Задача: результат анализа должен вставляться в текст, а не жить только в браузере.
Формат — обычный Markdown с YAML-frontmatter, который Obsidian понимает
из коробки: свойства, callout-блоки, таблицы.

Принципы те же, что у анализатора: никакой уверенности 100%, у каждого
срабатывания видно правило, снятые срабатывания не исчезают.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

TYPE_LABELS = {
    "anthropomorphism": "Антропоморфизм",
    "category_error": "Категориальная ошибка",
    "intentionality": "Путаница намерения",
    "emergence": "Вера в «магический порог»",
}


def _escape_yaml(value: str) -> str:
    return str(value).replace('"', "'").replace("\n", " ")


def _frontmatter(title: str, result: Dict[str, Any], source: str, url: str) -> str:
    analysis = result.get("ontology_analysis", result)
    rules = sorted({c.get("rule_id", "") for c in analysis.get("confusions", []) if c.get("rule_id")})
    lines = [
        "---",
        f'title: "{_escape_yaml(title)}"',
        f"created: {datetime.now().isoformat(timespec='seconds')}",
        "tags:",
        "  - онтология",
        "  - анализ-ии",
        "  - прагматичный-зануда",
        f'source: "{_escape_yaml(source)}"' if source else "source:",
        f'url: "{_escape_yaml(url)}"' if url else "url:",
        f'analysis_id: "{analysis.get("analysis_id", "")}"',
        f"confidence: {analysis.get('confidence', 0)}",
        "rules:",
        *[f'  - "{rule}"' for rule in rules],
        f"suppressed: {len(analysis.get('suppressed', []))}",
        "generator: ontology-ai-dialogue",
        "---",
        "",
    ]
    return "\n".join(lines)


def _confusion_block(index: int, confusion: Dict[str, Any]) -> str:
    label = TYPE_LABELS.get(confusion.get("type", ""), confusion.get("type", "Путаница"))
    confidence = confusion.get("confidence", 0)
    lines = [
        f"### {index}. {label} — {int(round(float(confidence) * 100))}%",
        "",
        f"> [!quote] Фрагмент",
        f"> «{confusion.get('matched_text', '').strip()}»",
        "",
        f"- **Что смешано:** {confusion.get('description', '').strip()}",
    ]
    rule = confusion.get("rule_id", "")
    if rule:
        lines.append(f"- **Правило:** `{rule}`")
    lines += [
        f"- **Вопрос:** {confusion.get('socratic_prompt', '').strip()}",
        f"- **Переформулировка:** {confusion.get('reframing_suggestion', '').strip()}",
        f"- **Кому выгодно:** {confusion.get('power_analysis', '').strip()}",
        f"- **Уязвимость:** {confusion.get('vulnerability_type', '').strip()}",
        "",
    ]
    return "\n".join(lines)


def render_markdown(
    result: Dict[str, Any],
    title: str = "",
    source: str = "",
    url: str = "",
) -> str:
    """Собирает Markdown-разбор из результата API/CLI."""
    analysis = result.get("ontology_analysis", result)
    text = result.get("original_text") or analysis.get("text") or ""
    confusions: List[Dict[str, Any]] = analysis.get("confusions", [])
    suppressed: List[Dict[str, Any]] = analysis.get("suppressed", [])
    prompts = result.get("socratic_prompts") or analysis.get("dialogue_prompts") or []

    if not title:
        title = "Онтологический разбор"
    parts = [_frontmatter(title, result, source, url), f"# {title}", ""]
    parts += ["> [!abstract] Исходный текст", f"> {text.strip()}", ""]

    if confusions:
        parts += ["## Что найдено", ""]
        for index, confusion in enumerate(confusions, 1):
            parts.append(_confusion_block(index, confusion))
    else:
        parts += [
            "## Что найдено",
            "",
            "Онтологических путаниц четырёх типов не обнаружено. Это не приговор тексту:",
            "анализатор видит только то, что описано правилами, и может ошибаться в обе стороны.",
            "",
        ]

    if suppressed:
        parts += ["## Снято лингвистическим стражем", ""]
        parts += ["| Тип | Фрагмент | Причина |", "|---|---|---|"]
        for item in suppressed:
            fragment = str(item.get("matched_text", "")).replace("|", "\\|")[:120]
            reason = str(item.get("reason", "")).replace("|", "\\|")
            parts.append(f"| {TYPE_LABELS.get(item.get('type', ''), item.get('type', ''))} | «{fragment}» | {reason} |")
        parts += [""]

    if prompts:
        parts += ["## Вопросы для диалога", ""]
        parts += [f"{index}. {prompt}" for index, prompt in enumerate(prompts, 1)]
        parts += [""]

    power = result.get("power_analysis")
    if power:
        parts += ["## Властные отношения", ""]
        parts.append(f"- **Тип:** `{power.get('primary_relation', power.get('relation_type', ''))}`")
        if power.get("explanation"):
            parts.append(f"- **Объяснение:** {power['explanation']}")
        for mechanism in power.get("mechanisms", [])[:3]:
            parts.append(f"- **Механизм:** {mechanism}")
        parts += [""]

    parts += [
        "## Право оспорить",
        "",
        "> [!warning] Это одна интерпретация",
        "> Система не утверждает, что текст «неправильный». Она показывает, где",
        "> формулировка смешивает уровни. Несогласие — часть метода: его можно",
        "> зафиксировать через `POST /api/v1/disagree` или просто переписать фразу.",
        "",
        f"*{analysis.get('disclaimer', result.get('disclaimer', ''))}*",
        "",
    ]
    return "\n".join(parts)
