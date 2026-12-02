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
    message = f"MWID heartbeat: {results} review results, {failures} new failures."
    rule_reviews = [entry["result"] for entry in report["results"] if entry.get("kind") == "rule"]
    if rule_reviews:
        queued = sum(entry["queued_rules"] for entry in rule_reviews)
        unavailable = sum(len(entry["failed_rules"]) for entry in rule_reviews)
        message += f" Rules: {queued} queued, {unavailable} source checks failed."
        held = sum(len(entry.get("held_rules", [])) for entry in rule_reviews)
        if held:
            message += f" {held} overdue rules held for Tax review."
        clustered = sum(len(entry.get("expiry_cluster_rules", [])) for entry in rule_reviews)
        if clustered:
            message += f" {clustered} rules have grouped expiries; see the review artifact."
    return message, bool(results or failures)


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
            if (os.environ.get("MWID_HEARTBEAT_NOTIFY_APPROVED") != "true"
                    or not os.environ.get("MWID_HEARTBEAT_NOTIFY_APPROVAL_ID")):
                return 0
            run_url = (f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}"
                       f"/actions/runs/{os.environ['GITHUB_RUN_ID']}")
            try:
                send_notification(json.loads(route_json), "MWID heartbeat", f"{message} {run_url}", approval_id=os.environ.get("MWID_HEARTBEAT_NOTIFY_APPROVAL_ID"))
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
