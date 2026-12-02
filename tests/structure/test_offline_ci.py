"""Keep the offline runner aligned with the hosted workflow."""

from contextlib import redirect_stdout
from datetime import date
import io
from pathlib import Path
import shlex
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml

from tools import check_all
from tools.check_all import OFFLINE_STEPS


ROOT = Path(__file__).resolve().parents[2]
HOSTED_STEPS = {
    "Reject force updates to build in CI",  # GitHub event payload.
    "Validate pushed build subjects",  # GitHub before and after SHAs.
    "Install CI dependencies",  # Network installation.
    "Verify tokenizer integrity",  # Input downloaded in the preceding step.
}
HOSTED_COMMANDS = {
    "curl --fail --location --retry 3 https://huggingface.co/mlx-community/Qwen3-0.6B-4bit/resolve/"
    "73e3e38d981303bc594367cd910ea6eb48349da8/tokenizer.json --output /tmp/mwid-tokenizer.json",
    "python3 tools/context_budget.py --tokenizer /tmp/mwid-tokenizer.json",
}


HOSTED_JOBS = {
    "windows-runtime": "Native Windows and clean founder dependency setup require a hosted Windows runner.",
}


class OfflineCITests(unittest.TestCase):
    def test_workflow_run_steps_are_covered(self):
        workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
        jobs = workflow["jobs"]
        self.assertEqual(set(jobs), {"validate", *HOSTED_JOBS})
        for name, reason in HOSTED_JOBS.items():
            self.assertTrue(reason.strip(), name)
            self.assertIn("python tools/check_all.py", [s.get("run") for s in jobs[name]["steps"]])
        dry_run = "python tools/check_all.py --simulate-renewal"
        step = next(s for s in jobs["validate"]["steps"] if s.get("run") == dry_run)
        self.assertEqual(step.get("if"), "github.event_name == 'push'")
        commands = []
        for step in workflow["jobs"]["validate"]["steps"]:
            command = step.get("run")
            if (not command or step.get("name") in HOSTED_STEPS
                    or command in HOSTED_COMMANDS or command == dry_run):
                continue
            args = shlex.split(command)
            self.assertIn(args[0], ("python", "python3"), command)
            commands.append(tuple(args[1:]))
        self.assertEqual(commands, list(OFFLINE_STEPS))

    def test_renewal_rejects_a_literal_live_rule_date(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = root / "rules" / "example.yaml"
            registry.parent.mkdir()
            original = "- rule: Fixture\n  checked: '2026-11-22'\n  next_check: '2026-12-01'\n"
            registry.write_text(original, encoding="utf-8")
            suite = root / "literal_date_suite.py"
            suite.write_text(
                "from pathlib import Path\n"
                "assert '2026-12-01' in Path('rules/example.yaml').read_text()\n",
                encoding="utf-8",
            )
            for args in (("init", "-q"), ("add", "."),
                         ("-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
                          "commit", "-qm", "fixture")):
                subprocess.run(["git", *args], cwd=root, check=True)
            with patch.object(check_all, "OFFLINE_STEPS", ((suite.name,),)):
                self.assertEqual(check_all.check(root), 0)
                output = io.StringIO()
                with patch.object(check_all, "india_today", return_value=date(2026, 12, 2)), redirect_stdout(output):
                    self.assertEqual(check_all.simulate_renewal(root), 1)
                self.assertIn("Failed: literal_date_suite.py", output.getvalue())
            self.assertEqual(registry.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
