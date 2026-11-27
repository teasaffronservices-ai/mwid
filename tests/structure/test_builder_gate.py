"""Verify fallback scheduling using a temporary Git repository."""

import os
from pathlib import Path
import subprocess
import sys
import shutil
import tempfile
import unittest

from tools.builder_gate import BUILD_REF, decision


class BuilderGateTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.git("init", "-q")
        self.now = 1795550400

    def git(self, *args, env=None):
        return subprocess.check_output(["git", *args], cwd=self.root, env=env, text=True).strip()

    def commit(self, subject, age):
        stamp = f"@{self.now - age} +0530"
        env = {
            **os.environ, "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
            "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp,
        }
        self.git("commit", "--quiet", "--allow-empty", "-m", subject, env=env)
        self.git("update-ref", BUILD_REF, "HEAD")
        return self.git("rev-parse", "HEAD")

    def test_no_codex_build(self):
        self.commit("claim: fixture", 20)
        self.assertEqual(decision(self.root, self.now), "go no Codex build commit")

    def test_recent_codex_build_still_wins_after_a_review_commit(self):
        build = self.commit("build codex: [fixture] build", 3 * 3600 + 59 * 60)
        self.commit("review: fixture", 20)
        self.assertEqual(decision(self.root, self.now), f"skip last Codex build {build}, age 14340s")

    def test_old_codex_build_allows_fallback(self):
        build = self.commit("build codex: [fixture] build", 4 * 3600 + 60)
        self.assertEqual(decision(self.root, self.now), f"go last Codex build {build}, age 14460s")

    def test_silence_threshold_ignores_claims_and_records_one_alert(self):
        build = self.commit("build codex: [fixture] build", 24 * 3600)
        self.commit("build codex: [fixture] claim next item", 20)
        board = self.root / "BUILD_BOARD.md"
        original = "# Build board\n\n## Waiting on Faiz\n\n- Existing item\n"
        board.write_text(original)
        self.assertNotIn("silent", decision(self.root, self.now - 1, record_silence=True))
        self.assertEqual(board.read_text(), original)
        self.assertIn("silent", decision(self.root, self.now))
        self.assertEqual(board.read_text(), original)
        self.assertIn(build, decision(self.root, self.now, record_silence=True))
        decision(self.root, self.now + 1, record_silence=True)
        updated = board.read_text()
        self.assertEqual(updated.count("[codex-silence-alert]"), 1)
        self.assertRegex(updated, r"2026-11-\d{2} \d{2}:\d{2} IST")
        self.assertIn(f"last Codex build `{build}`", updated)
        self.assertIn("- Existing item", updated)

    def test_shallow_clone_refuses_fallback_when_build_is_hidden(self):
        self.commit("build codex: [fixture] build", 3600)
        self.commit("review: fixture", 20)
        self.git("branch", "-M", "build")
        clone = self.root / "shallow"
        self.git("clone", "--quiet", "--depth", "1", "--branch", "build", self.root.as_uri(), str(clone))
        (clone / "tools").mkdir()
        shutil.copyfile(Path(__file__).resolve().parents[2] / "tools/builder_gate.py",
                        clone / "tools/builder_gate.py")
        result = subprocess.run([sys.executable, "tools/builder_gate.py"],
                                cwd=clone, text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("shallow checkout", result.stderr)
