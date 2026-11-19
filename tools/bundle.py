"""Build dist/MWID_CORE.md: one file any chat LLM can load (conversation mode). --check only verifies it builds."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
CORE = ["AGENTS.md", "START_HERE.md", "org/chart.yaml", "governance/permissions.yaml", "governance/security.md",
        "governance/automation_ladder.md", "models.yaml", "heartbeats.yaml", "org/agents/founder-office/chief-of-staff.md"]
out = ["# MWID core bundle (load this into any LLM; desks are loaded on demand)\n"]
for p in CORE:
    f = R / p
    if f.exists(): out += [f"\n\n## FILE: {p}\n\n", f.read_text()]
text = "".join(out)
if "--check" in sys.argv:
    print(f"bundle ok: {len(text)} chars, about {len(text)//4} tokens"); sys.exit(0)
(R / "dist").mkdir(exist_ok=True); (R / "dist/MWID_CORE.md").write_text(text); print("wrote dist/MWID_CORE.md", len(text))
