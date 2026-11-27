"""Прогон LLM-проверки на 25 фразах: сравнение с правилами.

Запуск:
    python tools/llm_run.py --live      # нужен ключ в переменных окружения
    python tools/llm_run.py --dry-run   # заглушка, проверка самого конвейера

Результат: reports/llm_run_<дата>.md — таблица «фраза / правила / LLM / вывод».
Живой прогон не подменяется демо: если ключа нет, скрипт честно скажет об этом.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path
from typing import Any, Dict

import yaml

ROOT = Path(__file__).resolve().parents[1]
for _path in (str(ROOT), str(ROOT / "tools")):
    if _path not in sys.path:
        sys.path.insert(0, _path)

from analyzer import OntologyAnalyzer  # noqa: E402
from llm_reviewer import LLMReviewer  # noqa: E402

PHRASES = ROOT / "tests" / "fixtures" / "phrases.yaml"
REPORTS = ROOT / "reports"


def stub_transport(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Детерминированная заглушка для проверки конвейера (не модель)."""
    text = payload["messages"][-1]["content"].lower()
    items = []
    if "понима" in text:
        items.append({"type": "anthropomorphism", "quote": "понимает", "reason": "заглушка", "confidence": 0.7})
    if "этик" in text or "ценност" in text:
        items.append({"type": "category_error", "quote": "этику", "reason": "заглушка", "confidence": 0.7})
    if "сложност" in text or "сознани" in text:
        items.append({"type": "emergence", "quote": "сознание", "reason": "заглушка", "confidence": 0.7})
    content = json.dumps({"confusions": items}, ensure_ascii=False)
    return {"choices": [{"message": {"content": content}}]}


def _ollama_model() -> str | None:
    """Ищет локальную модель в Ollama; предпочитает qwen2.5:7b."""
    import urllib.request

    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=2) as response:
            data = json.loads(response.read().decode("utf-8"))
    except Exception:
        return None
    names = [model.get("name", "") for model in data.get("models", [])]
    for preferred in ("qwen2.5:7b", "qwen2.5-coder:7b"):
        if preferred in names:
            return os.getenv("ONTOLOGY_LLM_MODEL") or preferred
    return os.getenv("ONTOLOGY_LLM_MODEL") or (names[0] if names else None)


def reviewer_from_env(live: bool) -> LLMReviewer | None:
    url = os.getenv("ONTOLOGY_LLM_URL") or os.getenv("ANTHROPIC_BASE_URL") or ""
    key = os.getenv("ONTOLOGY_LLM_KEY") or os.getenv("ANTHROPIC_API_KEY") or ""
    model = os.getenv("ONTOLOGY_LLM_MODEL") or ("claude-3-5-haiku-latest" if "anthropic" in url or "aitunnel" in url else "gpt-4o-mini")
    if not live:
        return LLMReviewer(url="stub://local", api_key="stub", model="stub-demo", transport=stub_transport)
    if not (url and key):
        local = _ollama_model()
        if local:
            return LLMReviewer(url="http://127.0.0.1:11434/v1", api_key="", model=local, timeout=180)
        return None
    reviewer = LLMReviewer(url=url, api_key=key, model=model)
    return reviewer if reviewer.enabled else None


def run(live: bool, limit: int = 25, out_dir: Path | None = None) -> int:
    phrases = yaml.safe_load(PHRASES.read_text(encoding="utf-8"))[:limit]
    reviewer = reviewer_from_env(live)
    if reviewer is None:
        print("Живой прогон невозможен: не заданы ONTOLOGY_LLM_URL и ONTOLOGY_LLM_KEY")
        print("(или ANTHROPIC_BASE_URL и ANTHROPIC_API_KEY).")
        print("Пример: $env:ONTOLOGY_LLM_KEY='sk-...'; python tools/llm_run.py --live")
        return 2

    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    rows, failures = [], 0
    for item in phrases:
        text = item["text"]
        expected = sorted(item.get("expected") or [])
        rules = sorted({c.confusion_type.value for c in analyzer.analyze_text(text).confusions})
        try:
            llm_raw = reviewer.review(text)
        except Exception:
            llm_raw = None
        if llm_raw is None:
            llm_raw = []
            failures += 1
        llm = sorted({c["type"] for c in llm_raw})
        rows.append({"text": text, "expected": expected, "rules": rules, "llm": llm})

    target_dir = Path(out_dir) if out_dir else REPORTS
    target_dir.mkdir(parents=True, exist_ok=True)
    out = target_dir / f"llm_run_{date.today().isoformat()}.md"
    mode = "живой" if live else "ДЕМО (заглушка, не модель)"
    lines = [
        f"# LLM-прогон: {mode}",
        "",
        f"- Фраз: {len(rows)}",
        f"- Модель: `{reviewer.model}`",
        f"- Ошибок вызова: {failures}",
        "",
        "| Фраза | Правила | LLM | Совпало |",
        "|---|---|---|---|",
    ]
    agree = 0
    for row in rows:
        both = set(row["rules"]) & set(row["llm"])
        agree += bool(both)
        lines.append(
            f"| {row['text'][:70]} | {', '.join(row['rules']) or '—'} | "
            f"{', '.join(row['llm']) or '—'} | {'да' if both else 'нет'} |"
        )
    lines += [
        "",
        f"Совпадений правил и LLM: {agree} из {len(rows)}.",
        "",
        "> [!note] Это не истина",
        "> LLM — вторая гипотеза, а не арбитр. Расхождения полезны: они показывают,",
        "> где правила не видят перефразировку или видят путаницу там, где её нет.",
        "",
    ]
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"отчёт: {out}")
    print(f"совпадений: {agree}/{len(rows)}; ошибок вызова: {failures}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LLM-прогон по фразам")
    parser.add_argument("--live", action="store_true", help="живой вызов модели (нужен ключ)")
    parser.add_argument("--dry-run", action="store_true", help="заглушка для проверки конвейера")
    args = parser.parse_args()
    sys.exit(run(live=args.live or not args.dry_run))
