"""Write a counts-only GitHub Actions summary or send an approved review notice."""

import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from surfaces.notify import send_notification  # noqa: E402


def review_message(report):
    results = len(report["results"])
    failures = len(report["failed_jobs"])
    return f"MWID heartbeat: {results} review results, {failures} new failures.", bool(results or failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notify", action="store_true")
    args = parser.parse_args()
    report_path = Path(os.environ["RUNNER_TEMP"]) / "mwid-heartbeat-report.json"
    report = json.loads(report_path.read_text()) if report_path.is_file() else {
        "results": [], "failed_jobs": [],
    }
    message, has_review = review_message(report)
    if args.notify:
        route_json = os.environ.get("MWID_HEARTBEAT_NOTIFY_ROUTE")
        if has_review and route_json:
            run_url = (f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}"
                       f"/actions/runs/{os.environ['GITHUB_RUN_ID']}")
            try:
                send_notification(json.loads(route_json), "MWID heartbeat", f"{message} {run_url}", None)
            except Exception:
                print("MWID heartbeat notification failed. Check the approved route.", file=sys.stderr)
                return 1
    else:
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a") as summary:
            summary.write(f"{message}\n")
        with Path(os.environ["GITHUB_OUTPUT"]).open("a") as output:
            output.write(f"has_review={str(has_review).lower()}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
