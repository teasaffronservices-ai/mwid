"""Offline tests for governance/rollback.py (traversal, absolute names, partial failure, round trip)."""
import importlib.util
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

SRC = Path(__file__).resolve().parents[2] / "governance" / "rollback.py"


class RollbackTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        os.environ["MWID_ROOT"] = str(self.tmp)
        self.addCleanup(os.environ.pop, "MWID_ROOT", None)
        spec = importlib.util.spec_from_file_location("rb_under_test", SRC)
        self.rb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.rb)
        for k, v in (("founder", "v1"), ("memory", "m1"), ("drafts", "d1")):
            (self.tmp / k).mkdir()
            (self.tmp / k / "f.txt").write_text(v)

    def read(self, k):
        return (self.tmp / k / "f.txt").read_text()

    def test_round_trip(self):
        name = self.rb.snapshot()
        (self.tmp / "founder" / "f.txt").write_text("changed")
        (self.tmp / "founder" / "extra.txt").write_text("x")
        self.rb.restore(name, founder_yes=True)
        self.assertEqual(self.read("founder"), "v1")
        self.assertFalse((self.tmp / "founder" / "extra.txt").exists())
        self.assertEqual(len(self.rb.listed()), 2)  # original plus pre-restore snapshot
        self.assertEqual([p.name for p in self.tmp.iterdir() if p.name.startswith(".restore")], [])

    def test_refuses_without_founder_yes(self):
        name = self.rb.snapshot()
        (self.tmp / "founder" / "f.txt").write_text("changed")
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
                    self.rb.restore(bad, founder_yes=True)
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
                self.rb.restore(name, founder_yes=True)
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
                self.rb.restore(name, founder_yes=True)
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
