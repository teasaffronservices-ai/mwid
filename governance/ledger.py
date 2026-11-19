"""Append-only ledger: one JSON line per action. python3 governance/ledger.py add <agent> <action> [note]"""
import json, sys, time
from pathlib import Path
L = Path(__file__).resolve().parent / "ledger"
def add(agent, action, note=""):
    L.mkdir(exist_ok=True)
    with (L / (time.strftime("%Y-%m") + ".jsonl")).open("a") as f:
        f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "agent": agent, "action": action, "note": note}) + "\n")
if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "add":
        add(sys.argv[2], sys.argv[3], " ".join(sys.argv[4:])); print("logged")
    else:
        print(__doc__)
