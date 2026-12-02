"""Smoke-test founder entry points under the runtime dependency set."""

import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[2]
DOCUMENTED_COMMAND = re.compile(
    r"(?<![\w./-])python(?:3(?:\.\d+)?)?[ \t]+"
    r"(?:(?P<script>(?:tools|governance|surfaces|scouts)/[\w./-]+\.py)"
    r"|-m[ \t]+(?P<module>(?:tools|governance|surfaces|scouts)(?:\.[a-zA-Z_]\w*)*))"
    r"(?![\w./-])"
)
IMPORT_SCRIPT = """
from pathlib import Path
import runpy
import sys

script = Path(sys.argv[1])
sys.path.insert(0, str(script.parent))
runpy.run_path(str(script))
"""


def documented_entry_points(root):
    documents = [root / name for name in ("START_HERE.md", "AGENTS.md", "README.md")]
    for folder in ("docs", "playbooks", "org"):
        documents.extend(sorted((root / folder).rglob("*.md")))
    commands = {}
    for document in documents:
        for match in DOCUMENTED_COMMAND.finditer(document.read_text(encoding="utf-8")):
            key = match.lastgroup, match.group(match.lastgroup)
            commands.setdefault(key, document.relative_to(root).as_posix())
    return commands


def command_import(root, kind, target, document):
    if kind == "script":
        path = root / target
        if path.is_file():
            return ["-c", IMPORT_SCRIPT, str(path)]
    else:
        path = root.joinpath(*target.split("."))
        if path.with_suffix(".py").is_file() or (path / "__main__.py").is_file():
            return ["-c", "import runpy, sys; runpy.run_module(sys.argv[1])", target]
    raise FileNotFoundError(f"{document} names missing {kind} {target}")


class FounderRuntimeTests(unittest.TestCase):
    def test_founder_entry_points_import(self):
        self.assertEqual(ZoneInfo("Asia/Kolkata").key, "Asia/Kolkata")
        commands = documented_entry_points(ROOT)
        self.assertTrue(commands, "No documented Python entry points discovered")
        for (kind, target), document in sorted(commands.items()):
            with self.subTest(target=target, document=document):
                print(f"Checking founder command {target}", flush=True)
                result = subprocess.run(
                    [sys.executable, *command_import(ROOT, kind, target, document)],
                    cwd=ROOT, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, f"{target} failed to import:\n{result.stderr}")

    def test_missing_documented_script_and_module_are_reported(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("START_HERE.md", "AGENTS.md", "README.md"):
                (root / name).touch()
            for document, command, kind, target in (
                ("AGENTS.md", "python3 tools/missing.py", "script", "tools/missing.py"),
                ("README.md", "python -m tools.missing_readme", "module", "tools.missing_readme"),
                ("org/agents/desk.md", "python3.12 -m tools.missing_desk", "module", "tools.missing_desk"),
            ):
                with self.subTest(document=document):
                    path = root / document
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(f"`{command}` and `python -m pip list`", encoding="utf-8")
                    discovered = documented_entry_points(root)
                    self.assertEqual(discovered, {(kind, target): document})
                    with self.assertRaisesRegex(FileNotFoundError, re.escape(document + " names missing")):
                        command_import(root, kind, target, discovered[kind, target])
                    path.write_text("", encoding="utf-8")

    def test_dashboard_cli_builds_offline(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            output = folder / "dashboard.html"
            ledger = folder / "ledger"
            ledger.mkdir()
            subprocess.run([
                sys.executable, str(ROOT / "surfaces/dashboard.py"),
                "--ledger", str(ledger), "--output", str(output),
            ], cwd=ROOT, check=True, capture_output=True)
            self.assertIn("Business state unknown", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
