"""Check whether Claude builder A should yield to a recent Codex build."""

from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BUILD_REF = "refs/remotes/origin/build"
WINDOW_SECONDS = 4 * 60 * 60  # Fallback window in BUILD_BOARD.md and docs/BUILDER.md.


def decision(root, now):
    latest = subprocess.check_output(
        ["git", "log", "-1", "--first-parent", "--grep=^build codex: ", "--format=%H %ct", BUILD_REF],
        cwd=root, text=True, stderr=subprocess.PIPE,
    ).strip()
    if not latest:
        return "go no Codex build commit"
    commit, timestamp = latest.split()
    age = now - int(timestamp)
    outcome = "skip" if age < WINDOW_SECONDS else "go"
    return f"{outcome} last Codex build {commit}, age {age}s"


def main():
    try:
        print(decision(ROOT, int(time.time())))
    except (OSError, subprocess.CalledProcessError, ValueError):
        print("Cannot check origin/build. Refresh the remote build ref before retrying.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
