"""Validate build subjects against explicit stable IDs in BUILD_BOARD.md."""
import argparse
import re
import subprocess
import sys
from pathlib import Path


def check_message(message, board):
    lines = message.splitlines()
    subject = lines[0].strip() if lines else ""
    if not subject:
        return ["empty commit subject"]
    if not re.match(r"build\b", subject, re.I):
        return []
    if len(subject) > 72:
        return ["build subject exceeds 72 characters; rewrite it without truncation"]
    match = re.fullmatch(r"build ([a-zA-Z0-9_-]+): \[([a-z0-9-]+)\] (\S.*)", subject)
    if not match:
        return ["build subject must be: build <builder>: [board-id] <specific change>"]
    ids = re.findall(r"^- \[[ xb]\] \[([a-z0-9-]+)\] ", board, re.M)
    if ids.count(match[2]) != 1:
        return ["board-id must identify exactly one BUILD_BOARD.md item"]
    if match[3].strip().lower() in {"work in progress", "wip", "update", "updates", "fix", "changes"}:
        return ["name the specific change instead of a generic progress label"]
    if any(c in subject for c in (chr(0x2013), chr(0x2014))):
        return ["subject contains a forbidden dash"]
    return []


def check_file(path, root):
    return check_message(Path(path).read_text(), (root / "BUILD_BOARD.md").read_text())


def check_push(repository, before, after):
    if not all(re.fullmatch(r"[0-9a-f]{40}", sha) for sha in (before, after)):
        raise ValueError("expected full Git push SHAs")
    if after == "0" * 40:
        return []

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repository, text=True)

    if before == "0" * 40:
        # Existing branches establish the history already present on GitHub.
        refs = git("for-each-ref", "--format=%(objectname)", "refs/remotes/origin")
        other_tips = [tip for tip in refs.splitlines() if tip != after]
        commits = git("rev-list", after, "--not", *other_tips).splitlines()
    else:
        commits = git("rev-list", f"{before}..{after}").splitlines()

    errors = []
    for commit in commits:
        message = git("show", "-s", "--format=%B", commit)
        if not re.match(r"build\b", message, re.I):
            continue
        board = git("show", f"{commit}:BUILD_BOARD.md")
        errors.extend(f"{commit[:12]}: {error}" for error in check_message(message, board))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--push-range", nargs=2, required=True, metavar=("BEFORE", "AFTER"))
    args = parser.parse_args()
    try:
        errors = check_push(Path(__file__).resolve().parents[1], *args.push_range)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"Cannot validate push range: {error}", file=sys.stderr)
        return 1
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
