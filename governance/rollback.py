"""Restore points for the founder's company data.

python3 governance/rollback.py snapshot
python3 governance/rollback.py list
python3 governance/rollback.py restore <name from list> --founder-yes

Restore refuses to run without --founder-yes (the founder's recorded yes).
It accepts only a name that `list` returns, builds the restored copy in a
temporary directory first, and only then swaps it in. If anything fails
before the swap, live data is untouched; if a swap fails, earlier swaps are
undone. Set MWID_ROOT to point at another checkout (used by the tests).
"""
import os
import re
import shutil
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(os.environ.get("MWID_ROOT") or Path(__file__).resolve().parents[1]).resolve()
SNAP = ROOT / "governance" / "snapshots"
KEEP = ["founder", "memory", "drafts"]
NAME = re.compile(r"^\d{8}-\d{6}(-\d{6}-[0-9a-f]{6})?$")  # older snapshots lack the suffix


def listed():
    """Names of complete snapshots, the only names restore accepts."""
    if not SNAP.is_dir():
        return []
    return sorted(p.name for p in SNAP.iterdir()
                  if NAME.match(p.name) and p.is_dir() and not p.is_symlink())


def snapshot():
    SNAP.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S") + "-%06d-" % (time.time_ns() // 1000 % 1000000)
    name = stamp + uuid.uuid4().hex[:6]
    tmp = SNAP / (".tmp-" + name)
    try:
        tmp.mkdir()
        for k in KEEP:
            if (ROOT / k).exists():
                shutil.copytree(ROOT / k, tmp / k, symlinks=True)
        os.replace(tmp, SNAP / name)  # a snapshot appears whole or not at all
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    print("snapshot", name)
    return name


def restore(name, founder_yes=False):
    if not founder_yes:
        sys.exit("restore needs the founder's recorded yes: re-run with --founder-yes")
    if name not in listed():
        sys.exit("no such snapshot: use a name printed by 'list'")
    src = SNAP / name
    snapshot()  # never lose the current state
    stage = ROOT / (".restore-" + uuid.uuid4().hex[:8])
    old = ROOT / (".restore-old-" + uuid.uuid4().hex[:8])
    swapped = []
    try:
        stage.mkdir(); old.mkdir()
        todo = [k for k in KEEP if (src / k).exists()]
        for k in todo:
            shutil.copytree(src / k, stage / k, symlinks=True)  # may fail: live data untouched
        for k in todo:
            if (ROOT / k).exists():
                os.replace(ROOT / k, old / k)
            swapped.append(k)
            os.replace(stage / k, ROOT / k)
    except BaseException as exc:
        for k in reversed(swapped):
            if (ROOT / k).exists():
                shutil.rmtree(ROOT / k, ignore_errors=True)
            if (old / k).exists():
                os.replace(old / k, ROOT / k)
        shutil.rmtree(stage, ignore_errors=True); shutil.rmtree(old, ignore_errors=True)
        sys.exit("restore failed, live data put back as it was: %s" % exc)
    shutil.rmtree(stage, ignore_errors=True); shutil.rmtree(old, ignore_errors=True)
    print("restored", name)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["snapshot"]:
        snapshot()
    elif a[:1] == ["list"]:
        print("\n".join(listed()) or "none")
    elif a[:1] == ["restore"] and len(a) >= 2:
        restore(a[1], "--founder-yes" in a[2:])
    else:
        print(__doc__)
