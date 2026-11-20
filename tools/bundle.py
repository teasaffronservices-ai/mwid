"""Build the public core bundle; missing required inputs fail closed."""
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
CORE = ["AGENTS.md", "START_HERE.md", "org/chart.yaml", "governance/permissions.yaml", "governance/security.md",
        "governance/automation_ladder.md", "models.yaml", "heartbeats.yaml", "org/agents/founder-office/chief-of-staff.md"]


def build(root=R):
    out = ["# MWID core bundle (load this into any LLM; desks are loaded on demand)\n"]
    for name in CORE:
        out += [f"\n\n## FILE: {name}\n\n", (root / name).read_text(encoding="utf-8")]
    return "".join(out)


def main():
    text = build()
    if "--check" in sys.argv:
        print(f"bundle ok: {len(text.encode())} UTF-8 bytes; use context_budget.py for token counts")
        return
    (R / "dist").mkdir(exist_ok=True)
    (R / "dist/MWID_CORE.md").write_text(text, encoding="utf-8")
    print("wrote dist/MWID_CORE.md", len(text))


if __name__ == "__main__":
    main()
