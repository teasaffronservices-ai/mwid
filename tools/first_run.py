"""Yes/no demo and optional local display preference. Standard library only."""
import argparse
import sys
import json
from importlib import metadata
import os
from pathlib import Path
if __package__:
    from . import daybook as db
else:
    import daybook as db

NAMES = {"food-d2c":"packaged food sales","marketplace-reseller":"marketplace resale",
         "service-freelancer":"freelance services"}


def setup_check(ask=None, version=None, installed=None):
    """Only inspect the selected interpreter. Never read credentials."""
    ask = ask or db.yes
    print("The offline demo needs no GitHub, Google or model account.")
    if not ask("Check Python and pinned local packages for scheduled mode?"):
        return None
    version = version or sys.version_info[:2]
    installed = installed or metadata.version
    ready = version == (3, 12)
    print(f"Python {version[0]}.{version[1]} (scheduled mode targets 3.12)")
    for line in (db.ROOT/"requirements/founder.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, pin = line.strip().split("==")
        try:
            found = installed(name)
        except metadata.PackageNotFoundError:
            found = "missing"
        print(f"{name} requires {pin}, found {found}")
        ready = ready and found == pin
    if not ready:
        print("Scheduled prerequisites incomplete. Use the offline demo or review START_HERE.md.")
    else:
        print("Package versions match. Model and account access remain untested.")
    print("No software installed, accounts connected or schedules started.")
    return ready


def run(home):
    print("Private demo. No sign-in, model, network, uploads or changes to business records.")
    prefs = home / ".mwid-demo.json"
    if not db.yes("Try a sample business without connecting your accounts?"):
        return
    previous = None
    if prefs.is_file() and db.yes("Read saved demo choices for this device?"):
        if prefs.is_symlink() or prefs.stat().st_size > 1024:
            raise ValueError("unexpected preferences")
        choice = json.loads(prefs.read_text(encoding="utf-8"))
        if choice["model"] in NAMES and type(choice["brief"]) is bool:
            previous = choice
    models = list(NAMES)
    if previous:
        models.remove(previous["model"])
        models.insert(0,previous["model"])
    for model in models:
        if not db.yes("Show "+NAMES[model]+"?"):
            continue
        data = json.loads((db.ROOT/"tests/businesses"/model/"fixture.json").read_text(encoding="utf-8"))
        report = db.review(data)
        print(db.render(report, brief=True))
        short = True
        if previous and not previous["brief"]:
            short = db.yes("Switch from the previous full view to exceptions only?")
        else:
            short = not db.yes("Show the full statement comparison too?")
        if not short:
            print(db.render(report).partition("## Statement cross-check")[2])
        if not prefs.exists() and db.yes(f"Save just sample type and view at {prefs} for next time?"):
            with os.fdopen(os.open(prefs,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),"w") as f:
                json.dump(dict(model=model,brief=short),f)
        print("No account connected. To reset choices remove the demo preferences file.")
        return
    print("Stopped without selecting a sample.")


if __name__ == "__main__":
    try:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--check-setup", action="store_true")
        if parser.parse_args().check_setup:
            if setup_check() is False:
                raise SystemExit(1)
        else:
            run(Path.home())
    except (ValueError, KeyError, TypeError, OSError):
        raise SystemExit("Could not complete demo. Check local preferences and sample files.")
