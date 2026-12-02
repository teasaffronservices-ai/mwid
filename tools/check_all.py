"""Run the offline validation and replay steps from GitHub CI."""

import argparse
from datetime import timedelta
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import yaml

try:
    from tools.rule_validation import EXPIRY_CLUSTER_LIMIT, WINDOW_DAYS, india_today
except ModuleNotFoundError:
    from rule_validation import EXPIRY_CLUSTER_LIMIT, WINDOW_DAYS, india_today


ROOT = Path(__file__).resolve().parents[1]
CI_OUTPUT = "/tmp/mwid-sim-ci"
OFFLINE_STEPS = (
    ('tools/validate.py',),
    ('tests/check_structure.py',),
    ('tools/bundle.py', '--check'),
    ('-m', 'unittest', 'discover', '-s', 'tests/context', '-v'),
    ('-m', 'unittest', 'discover', '-s', 'tests/onboarding', '-p', 'test_*.py'),
    ('-m', 'unittest', 'discover', '-s', 'tests/founder', '-p', 'test_*.py'),
    ('-m', 'unittest', 'discover', '-s', 'tests/desks', '-p', 'test_*.py'),
    ('-m', 'unittest', 'discover', '-s', 'tests/businesses', '-p', 'test_*.py'),
    ('-m', 'unittest', 'discover', '-s', 'tests/scouts', '-p', 'test_*.py'),
    ('-m', 'unittest', 'discover', '-s', 'tests/surfaces', '-p', 'test_*.py'),
    ('-m', 'unittest', 'discover', '-s', 'tests/languages', '-p', 'test_*.py'),
    ('-m', 'unittest', 'discover', '-s', 'tests/structure', '-p', 'test_*.py'),
    ('-m', 'unittest', 'discover', '-s', 'tests/sim', '-p', 'test_*.py'),
    ('tools/simulate.py', '--output', '/tmp/mwid-sim-ci'),
)


def check(root):
    failures = []
    with TemporaryDirectory(prefix="mwid-ci-") as temporary:
        for args in OFFLINE_STEPS:
            actual = [temporary if arg == CI_OUTPUT else arg for arg in args]
            label = " ".join(args)
            print(f"Running {label}", flush=True)
            if subprocess.run([sys.executable, *actual], cwd=root).returncode:
                failures.append(label)
    print(f"Offline CI: {len(OFFLINE_STEPS) - len(failures)}/{len(OFFLINE_STEPS)} steps passed.")
    for label in failures:
        print(f"Failed: {label}")
    return int(bool(failures))


def simulate_renewal(root):
    """Renew dates only in a disposable checkout with local Git history."""
    with TemporaryDirectory(prefix="mwid-renewal-") as temporary:
        scratch = Path(temporary) / "checkout"
        subprocess.run(["git", "clone", "--shared", "--quiet", str(root), str(scratch)],
                       check=True)
        paths = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached"],
            cwd=root, text=True, encoding="utf-8",
        )
        for relative in dict.fromkeys(paths.split("\0")[:-1]):
            source, target = root / relative, scratch / relative
            if source.is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
            elif target.is_file():
                target.unlink()
        today = india_today()
        index = 0
        for path in sorted((scratch / "rules").rglob("*.yaml")):
            rules = yaml.safe_load(path.read_text(encoding="utf-8"))
            for rule in rules:
                # The runbook uses a 30-day initial window. Cap each rolling
                # week at the count specified on the rule-expiry-cluster board item.
                due = today + timedelta(days=30 + WINDOW_DAYS * (index // EXPIRY_CLUSTER_LIMIT))
                rule["checked"] = today.isoformat()
                rule["next_check"] = due.isoformat()
                index += 1
            path.write_text(yaml.safe_dump(rules, sort_keys=False, allow_unicode=True), encoding="utf-8")
        print(f"Simulated {index} rule renewals in a temporary checkout.", flush=True)
        return check(scratch)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulate-renewal", action="store_true",
                        help="run all offline checks against a temporary synthetic renewal")
    args = parser.parse_args(argv)
    return simulate_renewal(ROOT) if args.simulate_renewal else check(ROOT)


if __name__ == "__main__":
    sys.exit(main())
