"""Оценка качества анализатора на размеченном наборе фраз.

Запуск:
    python tools/evaluate.py tests/fixtures/phrases.yaml

Печатает метрики по типам путаниц и по слою властных отношений.
Возвращает словарь с метриками (используется в тестах).
"""
import sys
from pathlib import Path
from typing import Any, Dict, List

import yaml

ROOT = Path(__file__).resolve().parents[1]
for _path in (str(ROOT), str(ROOT / "tools")):
    if _path not in sys.path:
        sys.path.insert(0, _path)

from analyzer import OntologyAnalyzer  # noqa: E402
from power_relations_analyzer import PowerRelationsAnalyzer  # noqa: E402

DEFAULT_DATASET = ROOT / "tests" / "fixtures" / "phrases.yaml"


def load_dataset(path: Path) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or []


def evaluate(dataset_path: Path = DEFAULT_DATASET) -> Dict[str, Any]:
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"))
    power = PowerRelationsAnalyzer()
    items = load_dataset(dataset_path)

    rows = []
    for item in items:
        text = item["text"]
        result = analyzer.analyze_text(text)
        predicted = sorted({c.confusion_type.value for c in result.confusions})
        expected = sorted(item.get("expected") or [])

        power_expected = item.get("expected_power")
        power_actual = None
        if power_expected:
            try:
                power_actual = power.analyze_power_relations(text).primary_relation.value
            except Exception:
                power_actual = None

        rows.append(
            {
                "text": text,
                "expected": expected,
                "predicted": predicted,
                "must_catch": bool(item.get("must_catch")),
                "power_expected": power_expected,
                "power_actual": power_actual,
            }
        )

    must = [r for r in rows if r["must_catch"] and r["expected"]]
    must_hit = [r for r in must if set(r["expected"]) & set(r["predicted"])]

    type_tp = sum(len(set(r["expected"]) & set(r["predicted"])) for r in rows)
    type_fp = sum(len(set(r["predicted"]) - set(r["expected"])) for r in rows if r["expected"])
    type_fn = sum(len(set(r["expected"]) - set(r["predicted"])) for r in rows if r["expected"])

    negatives = [r for r in rows if not r["expected"] and not r["power_expected"]]
    false_positives = [r for r in negatives if r["predicted"]]

    power_rows = [r for r in rows if r["power_expected"]]
    power_ok = [r for r in power_rows if r["power_actual"] == r["power_expected"]]

    metrics = {
        "total": len(rows),
        "must_catch_total": len(must),
        "must_catch_hit": len(must_hit),
        "must_catch_recall": round(len(must_hit) / len(must), 3) if must else 1.0,
        "type_precision": round(type_tp / (type_tp + type_fp), 3) if (type_tp + type_fp) else 1.0,
        "type_recall": round(type_tp / (type_tp + type_fn), 3) if (type_tp + type_fn) else 1.0,
        "negatives": len(negatives),
        "false_positives": len(false_positives),
        "power_total": len(power_rows),
        "power_ok": len(power_ok),
        "power_accuracy": round(len(power_ok) / len(power_rows), 3) if power_rows else 1.0,
        "rows": rows,
    }
    return metrics


def print_report(metrics: Dict[str, Any]) -> None:
    print(f"Фраз в наборе: {metrics['total']}")
    print(
        f"Очевидные случаи: {metrics['must_catch_hit']}/{metrics['must_catch_total']} "
        f"(recall {metrics['must_catch_recall']})"
    )
    print(
        f"Типы: precision {metrics['type_precision']}, recall {metrics['type_recall']}"
    )
    print(
        f"Ложные срабатывания на нейтральных: {metrics['false_positives']} из {metrics['negatives']}"
    )
    print(
        f"Властные отношения: {metrics['power_ok']}/{metrics['power_total']} "
        f"(accuracy {metrics['power_accuracy']})"
    )
    print("\nПропуски и лишние срабатывания:")
    for row in metrics["rows"]:
        expected, predicted = set(row["expected"]), set(row["predicted"])
        problems = []
        if row["must_catch"] and expected and not (expected & predicted):
            problems.append("ПРОПУСК")
        if expected - predicted:
            problems.append(f"не найдено: {sorted(expected - predicted)}")
        if predicted - expected and not row["power_expected"]:
            problems.append(f"лишнее: {sorted(predicted - expected)}")
        if row["power_expected"] and row["power_actual"] != row["power_expected"]:
            problems.append(f"власть: {row['power_actual']} вместо {row['power_expected']}")
        if problems:
            print(f"  - {row['text'][:90]}")
            print(f"    {'; '.join(problems)}")


def print_language_breakdown(dataset_path: Path = DEFAULT_DATASET) -> None:
    """Печатает метрики отдельно по языкам, если в наборе есть поле lang."""
    items = load_dataset(dataset_path)
    if not any("lang" in item for item in items):
        return
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"))
    for lang in sorted({item.get("lang") for item in items if item.get("lang")}):
        subset = [item for item in items if item.get("lang") == lang]
        positives = [i for i in subset if i.get("must_catch") and i.get("expected")]
        caught = 0
        false_positives = 0
        for item in subset:
            result = analyzer.analyze_text(item["text"])
            predicted = {c.confusion_type.value for c in result.confusions}
            if item.get("must_catch") and item.get("expected") and predicted & set(item["expected"]):
                caught += 1
            if not item.get("expected") and predicted:
                false_positives += 1
        recall = round(caught / len(positives), 3) if positives else 1.0
        print(
            f"  {lang}: {len(subset)} фрагментов, явных {len(positives)}, "
            f"найдено {caught} (recall {recall}), ложных {false_positives}"
        )


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATASET
    print_report(evaluate(path))
    print_language_breakdown(path)
