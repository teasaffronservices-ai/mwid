"""Run the offline validation and replay steps from GitHub CI."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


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


def main():
    failures = []
    with TemporaryDirectory(prefix="mwid-ci-") as temporary:
        for args in OFFLINE_STEPS:
            actual = [temporary if arg == CI_OUTPUT else arg for arg in args]
            label = " ".join(args)
            print(f"Running {label}", flush=True)
            if subprocess.run([sys.executable, *actual], cwd=ROOT).returncode:
                failures.append(label)
    print(f"Offline CI: {len(OFFLINE_STEPS) - len(failures)}/{len(OFFLINE_STEPS)} steps passed.")
    for label in failures:
        print(f"Failed: {label}")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
