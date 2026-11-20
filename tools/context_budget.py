"""Measure isolated public contexts with an explicitly selected local tokenizer."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# These limits are product acceptance criteria from BUILD_BOARD.md, not model limits.
CORE_LIMIT = 25000
DESK_LIMIT = 8000


def read(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"path outside checkout: {name}")
    return path.read_text(encoding="utf-8")


def join_files(root, names):
    return "\n\n".join(f"## FILE: {name}\n\n{read(root, name)}" for name in names)


def contexts(root=ROOT):
    # Import has no file-writing side effect.
    try:
        from tools.bundle import CORE, build
    except ModuleNotFoundError:
        from bundle import CORE, build
    result = {"core": (CORE, build(root))}
    for agent in sorted((root / "org/agents").rglob("*.md")):
        relative = agent.relative_to(root).as_posix()
        text = read(root, relative)
        if not text.startswith("---\n") or len(text.split("---")) < 3:
            raise ValueError(f"missing frontmatter: {relative}")
        match = re.search(r"^playbook:\s*(\S+)\s*$", text.split("---")[1], re.M)
        if not match:
            raise ValueError(f"missing playbook: {relative}")
        names = ["governance/permissions.yaml", "governance/security.md", relative, match[1]]
        result[relative.removeprefix("org/agents/").removesuffix(".md")] = (names, join_files(root, names))
    if len(result) == 1:
        raise ValueError("no desks found")
    return result


def measure(encode, root=ROOT):
    rows = []
    for name, (files, text) in contexts(root).items():
        count = len(encode(text))
        limit = CORE_LIMIT if name == "core" else DESK_LIMIT
        rows.append(dict(context=name, files=files, tokens=count, limit_exclusive=limit,
                         passed=count < limit, sha256=hashlib.sha256(text.encode()).hexdigest()))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tokenizer", required=True, type=Path, help="local tokenizer.json; never downloads or runs remote code")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    rows = measure(lambda text: tokenizer.encode(text, add_special_tokens=False).ids)
    report = dict(measured_at=datetime.now(timezone.utc).isoformat(), tokenizer_sha256=hashlib.sha256(args.tokenizer.read_bytes()).hexdigest(),
                  scope="public file payload only; excludes chat template, requests, history and response", contexts=rows)
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text)
    return 0 if all(row["passed"] for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
