# check_yaml_keys.py
import yaml
from pathlib import Path

print(f"{'Файл':<60} {'Top-level ключи'}")
print("-" * 100)

problems = []
for p in sorted(Path(".").rglob("*.yaml")):
    if ".venv" in p.parts or "node_modules" in p.parts:
        continue
    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
    except Exception as e:
        problems.append((p, f"YAML error: {e}"))
        print(f"❌ {str(p):<60} {e}")
        continue
    if not isinstance(data, dict):
        print(f"⚠️  {str(p):<60} корень не dict: {type(data).__name__}")
        continue
    non_ascii = [k for k in data if not str(k).isascii()]
    marker = "⚠️  РУС" if non_ascii else "✅ EN "
    print(f"{marker} {str(p):<60} {', '.join(map(str, list(data.keys())[:6]))}")
    if non_ascii:
        problems.append((p, f"русские ключи: {non_ascii}"))

print()
if problems:
    print(f"⚠️  Найдено проблем в {len(problems)} файлах:")
    for p, msg in problems:
        print(f"   {p}: {msg}")
else:
    print("✅ Все YAML в английском формате")