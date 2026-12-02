"""Offline tests for governance/rollback.py (traversal, absolute names, partial failure, round trip)."""
import importlib.util
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SRC = Path(__file__).resolve().parents[2] / "governance" / "rollback.py"


class RollbackTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        ledger_directory = self.tmp / "governance" / "ledger"
        self.enterContext(mock.patch.dict(os.environ, {
            "MWID_ROOT": str(self.tmp), "MWID_LEDGER_DIR": str(ledger_directory), "GITHUB_ACTIONS": "",
        }))
        spec = importlib.util.spec_from_file_location("rb_under_test", SRC)
        self.rb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.rb)
        for k, v in (("founder", "v1"), ("memory", "m1"), ("drafts", "d1")):
            (self.tmp / k).mkdir()
            (self.tmp / k / "f.txt").write_text(v)

    def approve(self, name):
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": ""}), \
                mock.patch.object(sys.stdin, "isatty", return_value=True), \
                mock.patch("builtins.input", return_value=name):
            self.rb.ledger.add(
                "founder", "runtime-approval",
                json.dumps({"action": "delete_files", "target": name,
                            "expires": (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()}),
                details={"category": "approvals", "approval_id": "restore-trial", "approval_status": "approved"},
                directory=self.tmp / "governance" / "ledger",
            )
        return "restore-trial"

    def test_noninteractive_ledger_cannot_issue_approval(self):
        response = subprocess.run([
            sys.executable, str(SRC.with_name("ledger.py")), "add-structured",
            "scheduled", "runtime-approval",
            '{"action":"delete_files","target":"fixture","expires":"2099-01-01T00:00:00+00:00"}',
        ], input='{"category":"approvals","approval_id":"trial","approval_status":"approved"}',
            text=True, capture_output=True)
        self.assertEqual(response.returncode, 1)
        self.assertFalse(list((self.tmp / "governance" / "ledger").glob("*.jsonl")))

    def test_scheduled_flag_without_ledger_approval_is_refused(self):
        name = self.rb.snapshot()
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
            with self.assertRaisesRegex(SystemExit, "scoped ledger approval"):
                self.rb.restore(name, founder_yes=True)

    def test_interactive_restore_issues_and_consumes_scoped_approval(self):
        name = self.rb.snapshot()
        (self.tmp / "founder" / "f.txt").write_text("changed")
        directory = self.tmp / "governance" / "ledger"
        with mock.patch.object(sys.stdin, "isatty", return_value=True), mock.patch(
                "builtins.input", return_value=name) as prompt:
            self.rb.restore(name, founder_yes=True)
        prompt.assert_called_once()
        prompt.assert_called_with(f"Type the snapshot name to restore ({name}): ")
        with next(directory.glob("*.jsonl")).open(encoding="utf-8") as stream:
            approval, started, restored = map(json.loads, stream)
        self.assertEqual(approval["category"], "approvals")
        self.assertEqual(json.loads(approval["note"])["target"], name)
        self.assertEqual(json.loads(started["note"])["approval_id"], approval["approval_id"])
        self.assertEqual(json.loads(restored["note"])["approval_id"], approval["approval_id"])
        self.assertEqual(self.read("founder"), "v1")

    def test_interactive_restore_cannot_proceed_without_approval_row(self):
        name = self.rb.snapshot()
        (self.tmp / "founder" / "f.txt").write_text("changed")
        with mock.patch.object(sys.stdin, "isatty", return_value=True):
            with mock.patch("builtins.input", return_value="wrong snapshot"):
                with self.assertRaisesRegex(SystemExit, "confirmation did not match"):
                    self.rb.restore(name, founder_yes=True)
            self.assertFalse(list((self.tmp / "governance" / "ledger").glob("*.jsonl")))
            self.assertEqual(self.read("founder"), "changed")
            self.assertEqual(self.rb.listed(), [name])
            with mock.patch("builtins.input", return_value=name), mock.patch.object(
                    self.rb.ledger, "add", return_value=None):
                with self.assertRaisesRegex(SystemExit, "approval missing"):
                    self.rb.restore(name, founder_yes=True)
        self.assertFalse(list((self.tmp / "governance" / "ledger").glob("*.jsonl")))
        self.assertEqual(self.read("founder"), "changed")
        self.assertEqual(self.rb.listed(), [name])

    def read(self, k):
        return (self.tmp / k / "f.txt").read_text()

    def test_round_trip(self):
        name = self.rb.snapshot()
        (self.tmp / "founder" / "f.txt").write_text("changed")
        (self.tmp / "founder" / "extra.txt").write_text("x")
        self.rb.restore(name, approval_id=self.approve(name))
        self.assertEqual(self.read("founder"), "v1")
        self.assertFalse((self.tmp / "founder" / "extra.txt").exists())
        self.assertEqual(len(self.rb.listed()), 2)  # original plus pre-restore snapshot
        self.assertEqual([p.name for p in self.tmp.iterdir() if p.name.startswith(".restore")], [])

    def test_manifest_restores_absence_and_records_receipt(self):
        shutil.rmtree(self.tmp / "drafts")
        name = self.rb.snapshot()
        (self.tmp / "drafts").mkdir()
        (self.tmp / "drafts" / "f.txt").write_text("new draft")
        self.rb.restore(name, approval_id=self.approve(name))
        self.assertFalse((self.tmp / "drafts").exists())
        ledger_dir = self.tmp / "governance" / "ledger"
        entries = next(ledger_dir.glob("*.jsonl")).read_text().splitlines()
        receipt = json.loads(json.loads(entries[-1])["note"])
        self.assertEqual(receipt["snapshot"], name)
        self.assertEqual(receipt["outcome"], "restored")
        self.assertEqual(receipt["approval_id"], "restore-trial")
        self.assertIn("drafts", receipt["folders"])
        pre_restore = self.rb.SNAP / receipt["pre_restore"]
        self.assertEqual((pre_restore / "drafts" / "f.txt").read_text(), "new draft")

    def test_snapshot_and_list_without_fcntl(self):
        windows = mock.Mock(LK_LOCK=1)
        spec = importlib.util.spec_from_file_location("rb_windows_test", SRC)
        rollback = importlib.util.module_from_spec(spec)
        output = io.StringIO()
        with mock.patch.dict(sys.modules, {"fcntl": None, "msvcrt": windows, "yaml": None}), redirect_stdout(output):
            spec.loader.exec_module(rollback)
            with mock.patch.object(sys, "argv", ["rollback", "snapshot", "--reason", "Windows trial"]):
                rollback.main()
            with mock.patch.object(sys, "argv", ["rollback", "list"]):
                rollback.main()
        name, = rollback.listed()
        self.assertIn(f"snapshot {name}", output.getvalue())
        self.assertIn("IST  'Windows trial'", output.getvalue())
        self.assertEqual(windows.locking.call_count, 2)
        for call in windows.locking.call_args_list:
            self.assertEqual(call.args[1:], (windows.LK_LOCK, 1))

    def test_cli_reason_ist_and_flag_first(self):
        subprocess.run([sys.executable, str(SRC), "snapshot", "--reason", "Before automation"],
                       check=True, capture_output=True)
        name, = self.rb.listed()
        result = subprocess.check_output([sys.executable, str(SRC), "list"], text=True)
        self.assertIn("IST  'Before automation'", result)
        subprocess.run([sys.executable, str(SRC), "restore", "--approval-id", self.approve(name), name],
                       check=True, capture_output=True)

    def test_interrupted_restore_blocks_cli_and_keeps_staging(self):
        staging = self.tmp / ".restore-old-saved"
        staging.mkdir()
        result = subprocess.run([sys.executable, str(SRC), "list"], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(staging.name, result.stderr)
        self.assertIn("ledger-and-rollback.md", result.stderr)
        self.assertTrue(staging.is_dir())

    def test_legacy_snapshot_preserves_unrecorded_folder(self):
        shutil.rmtree(self.tmp / "drafts")
        name = self.rb.snapshot()
        (self.rb.SNAP / name / self.rb.MANIFEST).unlink()
        (self.tmp / "drafts").mkdir()
        self.rb.restore(name, approval_id=self.approve(name))
        self.assertTrue((self.tmp / "drafts").is_dir())

    def test_refuses_without_founder_yes(self):
        name = self.rb.snapshot()
        (self.tmp / "founder" / "f.txt").write_text("changed")
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
            with self.assertRaises(SystemExit) as e:
                self.rb.restore(name)
        self.assertIn("--founder-yes", str(e.exception))
        self.assertEqual(self.read("founder"), "changed")
        self.assertEqual(len(self.rb.listed()), 1)

    def test_traversal_and_absolute_names_rejected(self):
        self.rb.snapshot()
        for bad in ("../..", "..", ".", "", str(self.tmp), "/etc", "../snapshots/x", "nope"):
            with self.subTest(bad=bad):
                with self.assertRaises(SystemExit):
                    self.rb.restore(bad, approval_id=self.approve(bad))
                self.assertEqual(self.read("founder"), "v1")
        self.assertEqual(len(self.rb.listed()), 1)

    def test_partial_failure_leaves_live_data(self):
        name = self.rb.snapshot()
        for k in ("founder", "memory", "drafts"):
            (self.tmp / k / "f.txt").write_text("live-" + k)
        real = shutil.copytree
        calls = []

        def flaky(src, dst, *a, **kw):
            calls.append(src)
            if Path(src).name == "memory" and ".restore-" in str(dst):
                raise OSError("disk full")
            return real(src, dst, *a, **kw)
        with mock.patch.object(self.rb.shutil, "copytree", flaky):
            with self.assertRaises(SystemExit):
                self.rb.restore(name, approval_id=self.approve(name))
        for k in ("founder", "memory", "drafts"):
            self.assertEqual(self.read(k), "live-" + k)

    def test_failed_swap_is_undone(self):
        name = self.rb.snapshot()
        for k in ("founder", "memory", "drafts"):
            (self.tmp / k / "f.txt").write_text("live-" + k)
        real = os.replace
        state = {"n": 0}

        def flaky(a, b):
            if ".restore-" in str(a) and Path(a).name == "memory" and ".restore-old" not in str(a):
                raise OSError("swap failed")
            return real(a, b)
        with mock.patch.object(self.rb.os, "replace", flaky):
            with self.assertRaises(SystemExit):
                self.rb.restore(name, approval_id=self.approve(name))
        for k in ("founder", "memory", "drafts"):
            self.assertEqual(self.read(k), "live-" + k)

    def test_snapshots_in_same_second_get_unique_names(self):
        names = {self.rb.snapshot() for _ in range(5)}
        self.assertEqual(len(names), 5)
        self.assertEqual(set(self.rb.listed()), names)

    def test_list_ignores_stray_entries(self):
        self.rb.snapshot()
        (self.rb.SNAP / "not-a-snapshot").mkdir()
        (self.rb.SNAP / ".tmp-x").mkdir()
        self.assertEqual(len(self.rb.listed()), 1)


if __name__ == "__main__":
    unittest.main()
