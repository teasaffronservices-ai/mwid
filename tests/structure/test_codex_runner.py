"""Runner handoff tests use mocks and never commit or push."""
import importlib.util
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import commit_message
spec = importlib.util.spec_from_file_location("mwid_runner", ROOT / "tools/mwid_codex_runner.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        (self.repo / "BUILD_BOARD.md").write_text("- [ ] [sample] Example\n")
        self.scope = patch.object(runner, "REPO", self.repo)
        self.scope.start()
        self.addCleanup(self.scope.stop)

    def test_complete_message_goes_only_through_gate(self):
        calls = []
        def run(args, **kwargs):
            calls.append((args, Path(args[-1]).read_text(), kwargs))
        with patch.object(runner, "git", return_value=subprocess.CompletedProcess([], 0)) as git:
            with patch.object(runner.subprocess, "run", side_effect=run):
                self.assertEqual(runner.commit_output("progress\nBUILT: [sample] enforce naming\n"),
                                 "[sample] enforce naming")
        git.assert_called_once_with("add", "-A")
        args, message, kwargs = calls[0]
        self.assertEqual(args[:2], ["sh", "tools/commit_build.sh"])
        self.assertEqual(message.splitlines()[0], "build codex: [sample] enforce naming")
        self.assertTrue(kwargs["check"])

    def test_bad_output_never_stages_or_commits(self):
        for text in ("", "NOTHING LEFT", "BUILT: work in progress", "BUILT: [sample]",
                     "BUILT: [sample] " + "x" * 80, "BUILT: [sample] enforce naming\ntrailing output"):
            with self.subTest(text=text), patch.object(runner, "git") as git:
                with self.assertRaises(ValueError):
                    runner.commit_output(text)
                git.assert_not_called()

    def test_rejected_gate_stops_before_push(self):
        with patch.object(runner, "git", return_value=subprocess.CompletedProcess([], 0)) as git:
            with patch.object(runner, "log"), patch.object(
                    runner.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "gate")):
                with self.assertRaises(subprocess.CalledProcessError):
                    runner.commit_output("BUILT: [sample] enforce naming")
        git.assert_called_once_with("add", "-A")

    def test_staged_private_fixture_is_reported_to_operator(self):
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        for directory in ("tools", "tests", "founder"):
            (self.repo / directory).mkdir()
        shutil.copyfile(ROOT / "tools/commit_build.sh", self.repo / "tools/commit_build.sh")
        shutil.copyfile(ROOT / "tests/check_structure.py", self.repo / "tests/check_structure.py")
        (self.repo / "tools/validate.py").write_text("raise SystemExit(0)\n")
        path = self.repo / "founder/fixture.txt"
        path.write_text("Synthetic private fixture")
        subprocess.run(["git", "add", "--", str(path)], cwd=self.repo, check=True)
        log = self.repo.parent / (self.repo.name + "-runner.log")
        self.addCleanup(log.unlink, missing_ok=True)
        with patch.object(runner, "LOG", log):
            outcome = runner.commit_output("BUILT: [sample] enforce naming")
        self.assertEqual(outcome, runner.PRIVATE_DATA_STAGED)
        self.assertIn("founder/fixture.txt", log.read_text())
        self.assertIn("git rm --cached", log.read_text())

    def test_push_checks_entire_pending_range(self):
        before, after = "a" * 40, "b" * 40
        for errors in ([], ["bad subject"]):
            replies = [subprocess.CompletedProcess([], 0, before + "\n"),
                       subprocess.CompletedProcess([], 0, after + "\n"),
                       subprocess.CompletedProcess([], 0)]
            with patch.object(runner, "git", side_effect=replies) as git:
                with patch.object(commit_message, "check_push", return_value=errors) as check:
                    if errors:
                        with self.assertRaises(ValueError):
                            runner.checked_push()
                        self.assertEqual(git.call_count, 2)
                    else:
                        runner.checked_push()
                        self.assertEqual(git.call_args.args, ("push", "origin", "build"))
                    check.assert_called_once_with(self.repo, before, after)

    def test_subject_boundary_and_unicode(self):
        prefix = "build codex: [sample] "
        board = (self.repo / "BUILD_BOARD.md").read_text()
        for char in ("x", "क"):
            subject = prefix + char * (72 - len(prefix))
            self.assertEqual(commit_message.check_message(subject, board), [])
            self.assertIn("72 characters", commit_message.check_message(subject + char, board)[0])
        self.assertEqual(commit_message.check_message("docs: " + "x" * 80, board), [])


if __name__ == "__main__":
    unittest.main()
