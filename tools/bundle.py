"""Build the public core bundle; missing required inputs fail closed."""
import sys
import hashlib
from pathlib import Path

R = Path(__file__).resolve().parents[1]
CORE = ["AGENTS.md", "START_HERE.md", "org/chart.yaml", "governance/permissions.yaml", "governance/security.md",
        "governance/automation_ladder.md", "models.yaml", "heartbeats.yaml", "org/agents/founder-office/chief-of-staff.md"]


# Permit the current catalogue and the historical context fixture at 66daff4dce.
HISTORICAL_MODELS_SHA256 = "0dc06a077e4d6c23a56351fc63dea200dd8b8fa58b63d7bb2313a68ebb30e25c"
PUBLIC_MODELS_SHA256 = "1fcf4f693aa0875e45d6625091eec9ada2c571b3f776aae08595070516573e6a"


def build(root=R):
    out = ["# MWID core bundle (load this into any LLM; desks are loaded on demand)\n"]
    for name in CORE:
        source = root / name
        if source.resolve() != root.resolve() / name:
            raise ValueError(f"Linked bundle input refused: {name}")
        content = source.read_text(encoding="utf-8")
        if name == "models.yaml" and hashlib.sha256(content.encode()).hexdigest() not in {PUBLIC_MODELS_SHA256, HISTORICAL_MODELS_SHA256}:
            content = "Local model settings omitted. Ask for a reviewed tier before using any model."
        out += [f"\n\n## FILE: {name}\n\n", content]
    return "".join(out)


def main():
    text = build()
    if "--check" in sys.argv:
        print(f"bundle ok: {len(text.encode())} UTF-8 bytes; use context_budget.py for token counts")
        return
    if (R / "dist").is_symlink() or (R / "dist/MWID_CORE.md").is_symlink():
        raise ValueError("Linked bundle output refused")
    (R / "dist").mkdir(exist_ok=True)
    (R / "dist/MWID_CORE.md").write_text(text, encoding="utf-8")
    print("wrote dist/MWID_CORE.md", len(text))


if __name__ == "__main__":
    main()
