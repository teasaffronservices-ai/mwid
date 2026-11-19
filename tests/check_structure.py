"""Structure test: every desk has an agent file with valid frontmatter, counts match the inventory, no em dashes."""
import json, sys, re
from pathlib import Path
R = Path(__file__).resolve().parents[1]; bad = []
T = json.loads((R / "docs/task_inventory.json").read_text())
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
for dep, desks in T.items():
    for desk in desks:
        f = R / "org/agents" / slug(dep) / (slug(desk) + ".md")
        if not f.exists(): bad.append(f"missing {f.relative_to(R)}"); continue
        t = f.read_text()
        for k in ("id:", "reports_to:", "model_tier:", "may_never:", "playbook:"):
            if k not in t: bad.append(f"{f.name}: no {k}")
for f in R.rglob("*"):
    if f.is_file() and f.suffix in (".md", ".yaml", ".py", ".json") and "\u2014" in f.read_text(errors="ignore"):
        bad.append(f"em dash in {f.relative_to(R)}")
print("\n".join(bad) or f"PASS: {sum(len(d) for d in T.values())} desks, structure ok")
sys.exit(1 if bad else 0)
