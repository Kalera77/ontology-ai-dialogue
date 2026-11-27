"""Бутстрап 95% CI для precision/recall/F1 на корпусе.

Запуск:
    python tools/bootstrap_ci.py [путь к корпусу]
"""
import random
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from analyzer import OntologyAnalyzer  # noqa: E402

DEFAULT = ROOT / "tests" / "fixtures" / "quotes_external_v2_2026-11-27.yaml"


def per_item(analyzer, items):
    rows = []
    for item in items:
        predicted = {c.confusion_type.value for c in analyzer.analyze_text(item["text"]).confusions}
        rows.append((set(item.get("expected") or []), predicted))
    return rows


def micro(rows):
    tp = sum(len(e & p) for e, p in rows)
    fp = sum(len(p - e) for e, p in rows)
    fn = sum(len(e - p) for e, p in rows)
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def bootstrap(rows, samples=5000, seed=42):
    rng = random.Random(seed)
    values = {"precision": [], "recall": [], "f1": []}
    for _ in range(samples):
        sample = [rows[rng.randrange(len(rows))] for _ in range(len(rows))]
        p, r, f = micro(sample)
        values["precision"].append(p)
        values["recall"].append(r)
        values["f1"].append(f)

    def interval(seq):
        seq = sorted(seq)
        return round(seq[int(0.025 * len(seq))], 3), round(seq[int(0.975 * len(seq)) - 1], 3)

    return {key: interval(val) for key, val in values.items()}


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"), enable_llm=False)
    items = yaml.safe_load(path.read_text(encoding="utf-8"))
    rows = per_item(analyzer, items)
    p, r, f = micro(rows)
    print(f"корпус: {len(items)}; positives: {sum(1 for i in items if i.get('expected'))}")
    print(f"micro: P={p:.3f} R={r:.3f} F1={f:.3f}")
    for key, (low, high) in bootstrap(rows).items():
        print(f"  {key:9} 95% CI: [{low}; {high}]")
    for genre in ("column", "marketing", "science"):
        subset = [item for item in items if item.get("genre") == genre]
        if not subset:
            continue
        gp, gr, gf = micro(per_item(analyzer, subset))
        print(f"  {genre:10} n={len(subset):3} P={gp:.2f} R={gr:.2f} F1={gf:.2f}")


if __name__ == "__main__":
    main()
