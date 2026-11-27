"""CI coverage contract with isolated synthetic workflows."""
import os
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
import yaml

spec = importlib.util.spec_from_file_location("structure", Path(__file__).resolve().parents[1] / "check_structure.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CoverageTests(unittest.TestCase):
    def test_build_force_update_guard_fails_closed_before_checkout(self):
        workflow_path = Path(__file__).resolve().parents[2] / ".github/workflows/ci.yml"
        steps = yaml.safe_load(workflow_path.read_text())["jobs"]["validate"]["steps"]
        guard = steps[0]
        self.assertEqual(
            guard["if"],
            "github.event_name == 'push' && github.event.ref == 'refs/heads/build'",
        )
        self.assertEqual(guard["env"]["PUSH_FORCED"], "${{ github.event.forced }}")
        self.assertEqual(guard["env"]["PUSH_BEFORE"], "${{ github.event.before }}")
        self.assertEqual(guard["env"]["PUSH_AFTER"], "${{ github.event.after }}")
        before, after = "a" * 40, "b" * 40
        for flag, expected in (("true", 1), ("", 1), ("false", 0)):
            with self.subTest(flag=flag):
                result = subprocess.run(
                    ["sh", "-c", guard["run"]], env={**os.environ, "PUSH_FORCED": flag, "PUSH_BEFORE": before, "PUSH_AFTER": after},
                    capture_output=True, check=False,
                )
                self.assertEqual(result.returncode, expected)
                if expected:
                    self.assertIn(f"Previous tip: {before}. New tip: {after}.", result.stdout.decode())
                else:
                    self.assertEqual(result.stdout, b"")

    def check(self, steps, files=("tests/new/test_case.py",), conditional=False):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in files:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("")
            target = root / ".github/workflows/ci.yml"
            target.parent.mkdir(parents=True)
            job = {"steps": steps}
            if conditional:
                job["if"] = "false"
            target.write_text(yaml.safe_dump({"jobs": {"test": job}}))
            return module.ci_coverage_errors(root)

    def test_new_folder_fails(self):
        self.assertEqual(self.check([]), ["CI missing unittest discovery for tests/new"])

    def test_explicit_command_passes(self):
        self.assertEqual(self.check([{"run": "python3 -m unittest discover -s tests/new -p 'test_*.py'"}]), [])

    def test_nested_folder_requires_discovery(self):
        self.assertTrue(self.check([{"run": "python3 -m unittest discover -s tests/new"}], ("tests/new/nested/test_case.py",)))

    def test_nonexecuting_mentions_fail(self):
        for prefix in ("# ", "echo "):
            self.assertTrue(self.check([{"run": prefix + "python3 -m unittest discover -s tests/new"}]))

    def test_optional_or_masked_steps_fail(self):
        command = "python3 -m unittest discover -s tests/new"
        for step in ({"run": command, "if": "false"},
                     {"run": command, "continue-on-error": True},
                     {"run": command + " || true"},
                     {"run": command + " -p test_one.py"}):
            self.assertTrue(self.check([step]))
        self.assertTrue(self.check([{"run": command}], conditional=True))

    def test_repository_workflow_covers_all_folders(self):
        self.assertEqual(module.ci_coverage_errors(Path(__file__).resolve().parents[2]), [])


if __name__ == "__main__":
    unittest.main()
