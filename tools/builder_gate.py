"""Check whether Claude builder A should yield to a recent Codex build."""

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BUILD_REF = "refs/remotes/origin/build"
WINDOW_SECONDS = 4 * 60 * 60  # Fallback window in BUILD_BOARD.md and docs/BUILDER.md.


SILENCE_SECONDS = 24 * 60 * 60  # Silence alert in BUILD_BOARD.md.
IST = timezone(timedelta(hours=5, minutes=30))
CLAIM_SUBJECT = re.compile(r"build codex: (?:\[[^]]+\] )?claim(?: |$)", re.I)


class BoardSectionError(ValueError):
    """The waiting section cannot be updated."""


class IncompleteHistoryError(ValueError):
    """The remote build history cannot support a fallback decision."""


def last_codex_build(root):
    shallow = subprocess.check_output(
        ["git", "rev-parse", "--is-shallow-repository"], cwd=root, text=True, stderr=subprocess.PIPE,
    ).strip()
    if shallow != "false":
        raise IncompleteHistoryError(
            "Cannot check origin/build in a shallow checkout. Run git fetch --unshallow origin build, then rerun this gate."
        )
    history = subprocess.check_output(
        ["git", "log", "--first-parent", "--grep=^build codex: ", "--format=%H %ct %s", BUILD_REF],
        cwd=root, text=True, stderr=subprocess.PIPE,
    )
    for row in history.splitlines():
        commit, timestamp, subject = row.split(" ", 2)
        if subject.startswith("build codex: ") and not CLAIM_SUBJECT.match(subject):
            return commit, int(timestamp)
    return None


def decision(root, now, *, record_silence=False):
    latest = last_codex_build(root)
    if latest is None:
        return "go no Codex build commit"
    commit, timestamp = latest
    age = now - timestamp
    outcome = "skip" if age < WINDOW_SECONDS else "go"
    report = f"{outcome} last Codex build {commit}, age {age}s"
    silent = age >= SILENCE_SECONDS
    if silent:
        report += ", Codex silent for at least 24 hours"
    if record_silence:
        update_alert(root, commit, now, silent=silent)
    return report


def update_alert(root, commit, now, *, silent):
    board = Path(root) / "BUILD_BOARD.md"
    contents = board.read_text(encoding="utf-8")
    title = "## Waiting on Faiz\n"
    before, heading, after = contents.partition(title)
    if not heading:
        raise BoardSectionError("Cannot update BUILD_BOARD.md: Waiting on Faiz section missing.")
    waiting, separator, remainder = after.partition("\n## ")
    prefix = "- [codex-silence-alert] "
    reference = f"last Codex build `{commit}`"
    current = []
    retained = []
    for line in waiting.splitlines(keepends=True):
        if line.startswith(prefix):
            if silent and not current and reference in line:
                current.append(line)
                retained.append(line)
        else:
            retained.append(line)
    if silent and not current:
        stamp = datetime.fromtimestamp(now, IST).strftime("%Y-%m-%d %H:%M IST")
        retained.insert(1 if retained and not retained[0].strip() else 0,
                        f"{prefix}{stamp}: {reference}. Check the Codex builder schedule.\n")
    updated = before + heading + "".join(retained) + separator + remainder
    if updated != contents:
        board.write_text(updated, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record-silence", action="store_true",
                        help="synchronize the silence alert in the build board")
    args = parser.parse_args()
    try:
        print(decision(ROOT, int(time.time()), record_silence=args.record_silence))
    except (IncompleteHistoryError, BoardSectionError) as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, subprocess.CalledProcessError, ValueError):
        print("Cannot check origin/build. Refresh the remote build ref before retrying.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
