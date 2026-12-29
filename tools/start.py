"""Switch the company on, or see what is running.

  python3 tools/start.py
  python3 tools/start.py --provider ollama --model MODEL
  python3 tools/start.py --provider google --model MODEL --key-env GEMINI_API_KEY

Setup writes the private file founder/models.yaml with every desk switched on.
Desks prepare private drafts. They never send, pay, sign, publish or delete.
"""
import argparse
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "founder/models.yaml"
BRIEF = ROOT / "founder/brief.md"


def desks():
    return sorted(f"{p.parent.name}.{p.stem}" for p in (ROOT / "org/agents").glob("*/*.md"))


def build(provider, model, *, url=None, key_env=None, limit=10, trust=False, share=False):
    runtime = {"provider": provider, "model": model}
    if provider == "openai-compatible":
        if not url:
            raise ValueError("--url is required for an OpenAI-compatible provider")
        runtime["url"] = url
    elif provider == "ollama" and url:
        runtime["base_url"] = url
    if provider != "ollama":
        if not key_env:
            raise ValueError("--key-env is required: the NAME of the variable that holds your key, never the key")
        runtime["key_env"] = key_env
    if limit < 1:
        raise ValueError("--limit must be at least 1")
    names = desks()
    heartbeat = {"timezone": "Asia/Kolkata", "enabled_desks": names, "max_desk_jobs_per_run": limit}
    if provider == "ollama" or share:
        heartbeat["facts_files"] = {name: str(BRIEF) for name in names}
        if provider != "ollama":
            heartbeat["facts_cloud_approved"] = {name: url or provider for name in names}
    tier = {"tested_models": [], "allow_untested_model": trust, "runtime": runtime}
    return {"heartbeat": heartbeat, **{name: dict(tier) for name in ("cheap", "mid", "strong")}}


def status(path=None):
    path = path or PRIVATE
    lines = []
    config = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else {}
    beat = config.get("heartbeat", {})
    lines.append(f"Desks switched on: {len(beat.get('enabled_desks', []))} of {len(desks())}")
    runtime = config.get("cheap", {}).get("runtime")
    if runtime:
        tested = bool(config["cheap"].get("tested_models"))
        mode = "passed safety report on file" if tested else (
            "not safety tested, drafts allowed by you" if config["cheap"].get("allow_untested_model")
            else "not safety tested, so desks stay held")
        lines.append(f"Model: {runtime['provider']} {runtime['model']} ({mode})")
    else:
        lines.append("Model: none set. Any AI chat or coding agent can still run the company by reading START_HERE.md")
    lines.append(f"Founder facts for desks: {'yes' if BRIEF.exists() else 'missing, write founder/brief.md'}")
    lines.append(f"Founder profile: {'yes' if (ROOT / 'founder/profile.md').exists() else 'missing, run onboarding'}")
    own = ROOT / "memory/tax-and-compliance/own-rules.yaml"
    lines.append(f"Rules for this exact business: {'on file, run tools/own_rules.py check' if own.exists() else 'not researched yet, run tools/own_rules.py plan'}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--provider", choices=("ollama", "openai-compatible", "anthropic", "google"))
    parser.add_argument("--model")
    parser.add_argument("--url")
    parser.add_argument("--key-env")
    parser.add_argument("--limit", type=int, default=10, help="most desk jobs in one run (default 10)")
    parser.add_argument("--allow-untested", action="store_true",
                        help="founder's choice: let a model without a passed safety report write private drafts")
    parser.add_argument("--share-facts", action="store_true",
                        help="founder's choice: send founder/brief.md to this online provider")
    parser.add_argument("--replace", action="store_true", help="replace the existing private setup")
    args = parser.parse_args(argv)
    if not args.provider:
        print(status())
        return 0
    if not args.model:
        parser.error("--model is required with --provider")
    if PRIVATE.exists() and not args.replace:
        parser.error("founder/models.yaml already exists. Add --replace to change it")
    try:
        config = build(args.provider, args.model, url=args.url, key_env=args.key_env, limit=args.limit,
                       trust=args.allow_untested, share=args.share_facts)
    except ValueError as error:
        parser.error(str(error))
    PRIVATE.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    print(status())
    print("Next: python3 tools/heartbeat.py --report drafts/today.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
