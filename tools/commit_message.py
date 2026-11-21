"""Validate build subjects against explicit stable IDs in BUILD_BOARD.md."""
import re
from pathlib import Path


def check_message(message, board):
    lines = message.splitlines()
    subject = lines[0].strip() if lines else ""
    if not subject:
        return ["empty commit subject"]
    if not re.match(r"build\b", subject, re.I):
        return []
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
