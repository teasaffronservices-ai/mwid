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
    if age >= SILENCE_SECONDS:
        report += ", Codex silent for at least 24 hours"
        if record_silence:
            record_alert(root, commit, now)
    return report


def record_alert(root, commit, now):
    board = Path(root) / "BUILD_BOARD.md"
    contents = board.read_text(encoding="utf-8")
    title = "## Waiting on Faiz\n"
    if title not in contents:
        raise ValueError("Waiting on Faiz section missing")
    before, after = contents.split(title, 1)
    waiting, _, _ = after.partition("\n## ")
    reference = f"last Codex build `{commit}`"
    if any(line.startswith("- [codex-silence-alert]") and reference in line
           for line in waiting.splitlines()):
        return
    stamp = datetime.fromtimestamp(now, IST).strftime("%Y-%m-%d %H:%M IST")
    line = f"- [codex-silence-alert] {stamp}: {reference}. Check the Codex builder schedule."
    board.write_text(before + title + "\n" + line + "\n" + after, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record-silence", action="store_true",
                        help="record a silence alert in the build board")
    args = parser.parse_args()
    try:
        print(decision(ROOT, int(time.time()), record_silence=args.record_silence))
    except IncompleteHistoryError as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, subprocess.CalledProcessError, ValueError):
        print("Cannot check origin/build. Refresh the remote build ref before retrying.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
