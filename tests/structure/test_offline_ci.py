"""Keep the offline runner aligned with the hosted workflow."""

from pathlib import Path
import shlex
import unittest

import yaml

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
        commands = []
        for step in workflow["jobs"]["validate"]["steps"]:
            command = step.get("run")
            if not command or step.get("name") in HOSTED_STEPS or command in HOSTED_COMMANDS:
                continue
            args = shlex.split(command)
            self.assertIn(args[0], ("python", "python3"), command)
            commands.append(tuple(args[1:]))
        self.assertEqual(commands, list(OFFLINE_STEPS))


if __name__ == "__main__":
    unittest.main()
