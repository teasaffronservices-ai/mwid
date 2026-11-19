"""Restore points for the founder's company data. python3 governance/rollback.py snapshot | list | restore <name>"""
import shutil, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; SNAP = ROOT / "governance" / "snapshots"
KEEP = ["founder", "memory", "drafts"]
def snapshot():
    d = SNAP / time.strftime("%Y%m%d-%H%M%S"); d.mkdir(parents=True)
    for k in KEEP:
        if (ROOT / k).exists(): shutil.copytree(ROOT / k, d / k)
    print("snapshot", d.name)
def restore(name):
    d = SNAP / name
    if not d.exists(): sys.exit("no such snapshot")
    snapshot()  # never lose the current state
    for k in KEEP:
        if (d / k).exists():
            shutil.rmtree(ROOT / k, ignore_errors=True); shutil.copytree(d / k, ROOT / k)
    print("restored", name)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["snapshot"]: snapshot()
    elif a[:1] == ["list"]: print("\n".join(sorted(p.name for p in SNAP.glob("*"))) if SNAP.exists() else "none")
    elif a[:1] == ["restore"] and len(a) > 1: restore(a[1])
    else: print(__doc__)
