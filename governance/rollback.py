"""Restore points for the founder's company data.

python3 governance/rollback.py snapshot --reason "Before changing the automation"
python3 governance/rollback.py list
python3 governance/rollback.py restore <name from list> --approval-id recorded-id

Restore requires scoped ledger approval. The interactive shortcut records it.
It accepts only a name that `list` returns, builds the restored copy in a
temporary directory first, and only then swaps it in. If anything fails
before the swap, live data is untouched; if a swap fails, earlier swaps are
undone. Set MWID_ROOT to point at another checkout (used by the tests).
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
import re
import shutil
import sys
import time
import uuid
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from governance import ledger
from governance.action_guard import require_action

ROOT = Path(os.environ.get("MWID_ROOT") or Path(__file__).resolve().parents[1]).resolve()
SNAP = ROOT / "governance" / "snapshots"
IST = timezone(timedelta(hours=5, minutes=30), "IST")
MANIFEST = "manifest.json"
KEEP = ["founder", "memory", "drafts"]
NAME = re.compile(r"^\d{8}-\d{6}(-\d{6}-[0-9a-f]{6})?$")  # older snapshots lack the suffix


def listed():
    """Names of complete snapshots, the only names restore accepts."""
    if not SNAP.is_dir():
        return []
    return sorted(p.name for p in SNAP.iterdir()
                  if NAME.match(p.name) and p.is_dir() and not p.is_symlink())


def snapshot(reason=""):
    created = datetime.now(IST)
    SNAP.mkdir(parents=True, exist_ok=True)
    stamp = created.strftime("%Y%m%d-%H%M%S") + "-%06d-" % (time.time_ns() // 1000 % 1000000)
    name = stamp + uuid.uuid4().hex[:6]
    tmp = SNAP / (".tmp-" + name)
    try:
        tmp.mkdir()
        folders = []
        for k in KEEP:
            source = ROOT / k
            if source.is_symlink() or (source.exists() and not source.is_dir()):
                raise ValueError(f"Expected a real directory: {k}")
            if source.is_dir():
                shutil.copytree(source, tmp / k, symlinks=True)
                folders.append(k)
        (tmp / MANIFEST).write_text(json.dumps({
            "created": created.isoformat(), "reason": reason, "folders": folders,
        }), encoding="utf-8")
        os.replace(tmp, SNAP / name)  # a snapshot appears whole or not at all
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    print("snapshot", name)
    return name


def snapshot_folders(src):
    folders = []
    for k in KEEP:
        folder = src / k
        if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
            raise ValueError(f"Invalid snapshot directory: {k}")
        if folder.is_dir():
            folders.append(k)
    manifest = src / MANIFEST
    if manifest.is_symlink():
        raise ValueError("Snapshot manifest must be a regular file")
    if not manifest.exists():
        # Legacy snapshots have no inventory. Preserve folders they omit.
        return folders, False
    metadata = json.loads(manifest.read_text(encoding="utf-8"))
    if metadata["folders"] != folders:
        raise ValueError("Snapshot contents differ from its manifest")
    return folders, True


def restore_receipt(name, pre_restore, swapped, outcome, approval_id):
    ledger.add("rollback", "restore", json.dumps({
        "snapshot": name, "pre_restore": pre_restore, "folders": swapped,
        "outcome": outcome, "approval_id": approval_id,
    }), directory=Path(os.environ.get("MWID_LEDGER_DIR", ROOT / "governance" / "ledger")))


def interrupted():
    leftovers = sorted(p.name for p in ROOT.glob(".restore-*"))
    if leftovers:
        sys.exit(
            "Interrupted restore staging found: " + ", ".join(leftovers)
            + ". Pause writers and follow interrupted restore recovery in "
            "playbooks/governance/ledger-and-rollback.md."
        )


def restore(name, founder_yes=False, *, approval_id=None):
    interrupted()
    if name not in listed():
        sys.exit("no such snapshot: use a name printed by 'list'")
    src = SNAP / name
    folders, has_manifest = snapshot_folders(src)
    directory = Path(os.environ.get("MWID_LEDGER_DIR", ROOT / "governance" / "ledger"))
    try:
        if founder_yes and not approval_id:
            if os.environ.get("GITHUB_ACTIONS") or not sys.stdin.isatty():
                raise PermissionError("delete_files requires a scoped ledger approval ID outside a local terminal")
            approval_id = str(uuid.uuid4())
            expires = datetime.now(timezone.utc) + timedelta(minutes=10)
            ledger.add("founder", "runtime-approval", json.dumps({
                "action": "delete_files", "target": name, "expires": expires.isoformat(),
            }), details={"category": "approvals", "approval_id": approval_id,
                         "approval_status": "approved"}, directory=directory)
        require_action("delete_files", target=name, approval_id=approval_id, directory=directory)
    except (OSError, EOFError) as error:
        sys.exit(f"Restore blocked: {error}. Supply --approval-id for a ledger approval or use --founder-yes in a local terminal.")
    pre_restore = snapshot(f"Before restoring {name}")
    restore_receipt(name, pre_restore, [], "started", approval_id)
    stage = ROOT / (".restore-" + pre_restore)
    old = ROOT / (".restore-old-" + pre_restore)
    swapped = []
    try:
        stage.mkdir()
        old.mkdir()
        for k in folders:
            shutil.copytree(src / k, stage / k, symlinks=True)
        targets = KEEP if has_manifest else folders
        for k in targets:
            had_live = (ROOT / k).exists()
            swapped.append((k, had_live))
            if had_live:
                os.replace(ROOT / k, old / k)
            if k in folders:
                os.replace(stage / k, ROOT / k)
        restore_receipt(name, pre_restore, [k for k, _ in swapped], "restored", approval_id)
    except BaseException as exc:
        try:
            for k, had_live in reversed(swapped):
                if had_live and not (old / k).exists():
                    continue
                if (ROOT / k).exists():
                    os.replace(ROOT / k, stage / k)
                if had_live:
                    os.replace(old / k, ROOT / k)
        except OSError:
            restore_receipt(name, pre_restore, [k for k, _ in swapped], "recovery needed", approval_id)
            sys.exit(f"Restore interrupted. Preserve staging and recover from {pre_restore}.")
        shutil.rmtree(stage, ignore_errors=True)
        shutil.rmtree(old, ignore_errors=True)
        restore_receipt(name, pre_restore, [k for k, _ in swapped], "rolled back", approval_id)
        sys.exit(f"restore failed, live data put back as it was: {exc}")
    shutil.rmtree(stage)
    shutil.rmtree(old)
    print("restored", name)


def lock_snapshots(lock):
    try:
        import fcntl
    except ModuleNotFoundError:
        import msvcrt

        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
    else:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)


def main():
    parser = argparse.ArgumentParser(description="Manage company restore points.")
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("snapshot")
    create.add_argument("--reason", default="")
    commands.add_parser("list")
    recover = commands.add_parser("restore")
    recover.add_argument("name")
    recover.add_argument("--approval-id")
    recover.add_argument("--founder-yes", action="store_true")
    args = parser.parse_args()

    interrupted()
    SNAP.mkdir(parents=True, exist_ok=True)
    with (SNAP / ".lock").open("a+b") as lock:
        lock_snapshots(lock)
        interrupted()
        if args.command == "snapshot":
            snapshot(args.reason)
        elif args.command == "list":
            for name in listed():
                manifest = SNAP / name / MANIFEST
                if manifest.is_file() and not manifest.is_symlink():
                    info = json.loads(manifest.read_text(encoding="utf-8"))
                    created = datetime.fromisoformat(info["created"]).astimezone(IST)
                    print(f"{name}  {created:%Y-%m-%d %H:%M:%S} IST  {info['reason']!r}")
                else:
                    print(f"{name}  legacy timestamp zone and reason unknown")
        else:
            restore(args.name, args.founder_yes, approval_id=args.approval_id)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
