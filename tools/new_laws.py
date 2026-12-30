"""Find State and central laws listed after MWID last compared its duties with them.

  python3 tools/new_laws.py show "Maharashtra"   list what is new for a State and for all of India
  python3 tools/new_laws.py accept               builder only: after comparing every new law with the duties, mark all as known

It reads the lists kept by PRS Legislative Research. They hold Acts, Bills and Ordinances. Rules, circulars and
notifications of a ministry, a regulator or a city are not in them, so each duty still needs its own search:
python3 mwid.py legal latest DUTY. A name in a list says only that something may have changed, never what the law now says.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rule_validation import india_today  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KNOWN = ROOT / "legal/laws_known.txt"
SITE = "https://prsindia.org"
INDIA = "All of India"
PAGES = 10  # 50 names each. More than any State passes in a year.

# Words in a new law's name that point to a duty State law decides. A wide law can touch all of them.
SUBJECTS = {
    "shops": r"\bshops\b|commercial establishment|shop and establishment",
    "trade_licence": r"municipal|\bnagar\b|panchayat|municipal corporation|trade|local bod|urban region",
    "fire": r"\bfire\b",
    "building": r"municipal|\bnagar\b|panchayat|town|planning|building|apartment|urban|metropolitan",
    "alcohol_licence": r"excise|prohibition act|\(prohibition\)|liquor|abkari|intoxic",
    "outdoor_ads": r"advertis|hoarding|deface|disfigure|municipal|panchayat|urban region",
    "eating_house": r"police|eating|hotel|restaurant|municipal|public health|obscene dance",
    "spa_rules": r"\bspa\b|massage|public health|police",
}
WIDE = r"vishwas|ease of doing|speed of doing|right to business|business reforms|repealing|pradesh repeal|omnibus|decriminali|deregulat|single window|saral"
NOT_A_LAW_FOR_BUSINESS = r"appropriation|salar|pension|vote on account|universit"


def fetch(url):
    """Return the page, or None when it did not open."""
    done = subprocess.run(["curl", "-sL", "--connect-timeout", "8", "-m", "40", "-w", "\n%{http_code}", url], capture_output=True, text=True, errors="replace")
    body, _, code = done.stdout.rpartition("\n")
    return body if done.returncode == 0 and code == "200" else None


def slug(place):
    return re.sub(r"[^a-z]+", "-", place.lower()).strip("-")


def names(page):
    """{key: (title, place, address)} for each law named on a list page."""
    found = {}
    for address, title in re.findall(r'href="([^"]*bills_acts/[^"]+)"[^>]*>(.*?)</a>', page, re.S):
        title = " ".join(unescape(re.sub(r"<[^>]+>", " ", title)).split())
        key = address.split("bills_acts/", 1)[1]
        place = key.split("/")[1] if "_states/" in key else ""
        if title:
            found[key] = (title, place, address if address.startswith("http") else SITE + "/" + address.lstrip("/"))
    return found


def one_list(path, place, year, fetch):
    """Read a list page by page. None means it did not open, which is never the same as nothing new."""
    found = {}
    for number in range(1, PAGES + 1):
        page = fetch(f"{SITE}/{path}?" + urlencode({"title": "", "state": place, "year": year, "page": number, "per-page": 50}))
        if page is None or "PRS" not in page:
            return None
        here = {k: v for k, v in names(page).items() if k not in found}
        found.update(here)
        if path == "acts/parliament" or not here:
            break
    return found


def read_known(path=None):
    lines = (path or KNOWN).read_text(encoding="utf-8").splitlines()
    return {line for line in lines if line and not line.startswith("#")}


def compared_on(path=None):
    if not (path or KNOWN).exists():
        return "never"
    return re.search(r"\d{4}-\d\d-\d\d", (path or KNOWN).read_text(encoding="utf-8"))[0]


def core(title):
    """The name of the main Act: without amendment words, the year and the kind of paper."""
    text = re.sub(r"\([^)]*(amendment|validation)[^)]*\)|\b(the|act|bill|ordinance|amendment|\d{4}|of|and)\b|[^a-z ]", " ", title.lower())
    return " ".join(text.split())


def touches(title, place, duties):
    """Which recorded duties this law may change, judged by its name alone."""
    name = core(title)
    same = [d["id"] for d in duties if d.get("states") != "all" and len(name.split()) > 1
            and any(f" {name} " in f" {core(law)} " for law in (d["law"], *(m["law"] for m in d.get("also", []))))]
    if place == INDIA:
        return same
    wide = re.search(WIDE, title, re.I)
    return same + [key for key, words in SUBJECTS.items() if wide or re.search(words, title, re.I)]


def everywhere():
    """Every State and Union territory with a page in MWID."""
    import yaml
    pages = yaml.safe_load((ROOT / "legal/state_pages.yaml").read_text(encoding="utf-8"))
    return sorted({place for known in pages.values() for place in known})


def scan(places, duties, today=None, fetch=None, known=None):
    """Return {"date", "places", "since", "laws", "unread"}. unread names the lists that did not open."""
    today, fetch = today or india_today(), fetch or globals()["fetch"]
    known = read_known() if known is None else known
    years = (today.year, today.year - 1)
    jobs = [("acts/parliament", "", INDIA, y) for y in years]
    jobs += [(path, place, place, y) for place in places for path in ("acts/states", "bills/states") for y in years]
    with ThreadPoolExecutor(6) as pool:
        lists = list(pool.map(lambda j: one_list(j[0], j[1], j[3], fetch), jobs))
    laws, unread = {}, []
    for (path, _, place, year), found in zip(jobs, lists):
        if found is None:
            unread.append(f"{place}, {path.split('/')[0]} of {year}")
            continue
        for key, (title, where, address) in found.items():
            if key in known or re.search(NOT_A_LAW_FOR_BUSINESS, title, re.I) or where and where != slug(place):
                continue
            laws[key] = {"title": title, "place": place, "source": address, "passed": key.startswith("acts"),
                         "touches": touches(title, place, duties)}
    return {"date": today.isoformat(), "places": list(places), "since": compared_on(), "laws": list(laws.values()), "unread": unread}


def lines(found, titles):
    """What to say. A list that did not open is said aloud."""
    said = []
    for law in found["laws"]:
        if law["touches"]:
            kind = "passed" if law["passed"] else "a Bill or Ordinance, ask whether it has started"
            said.append(f"- {law['place']}: {law['title']} ({kind}). It may change: {'; '.join(titles.get(t, t) for t in law['touches'])}. {law['source']}")
    rest = [law for law in found["laws"] if not law["touches"]]
    if rest:
        said.append("- Other new names. Look only if one fits this business: " + "; ".join(f"{law['place']}: {law['title']}" for law in rest[:25])
                    + (f"; and {len(rest) - 25} more" if len(rest) > 25 else ""))
    if found["unread"]:
        said.append("- NOT READ, these lists did not open: " + "; ".join(found["unread"]) + ". Search for new laws yourself.")
    return said or [f"- No new Act, Bill or Ordinance is listed since {found['since']}."]


def public_section(found, titles):
    """For the page an AI with only the link reads."""
    return "\n".join(["", f"## New laws since MWID last compared its duties ({found['since']})", "",
                      "Names from the lists of PRS Legislative Research, read by code. A name says that something may have changed, not what the law now says. "
                      "Read the ones of the founder's State and of India before advising on a duty they may change. "
                      "Rules, circulars and city orders are not in these lists: search for those too.", "", *lines(found, titles)]) + "\n"


def accept(today=None, fetch=None):
    """Write every law listed now into the known file. Only after each new one was compared with the duties."""
    today = today or india_today()
    found = scan(everywhere(), [], today, fetch, set())
    if found["unread"]:
        raise ValueError("not every list opened: " + "; ".join(found["unread"]))
    keys = sorted({law["source"].split("bills_acts/", 1)[1] for law in found["laws"]})
    KNOWN.write_text(f"# Laws listed when the duties were last compared with new laws, on {today.isoformat()}. Written by tools/new_laws.py accept.\n"
                     "# Being in this file means only that a law is not new. It does not mean that MWID holds every rule in it.\n"
                     + "\n".join(keys) + "\n", encoding="utf-8")
    return len(keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("show").add_argument("state", nargs="+")
    commands.add_parser("accept")
    args = parser.parse_args()
    if args.command == "accept":
        print(f"{accept()} laws marked as known.")
        return
    import legal
    data = legal.load()
    print("\n".join(lines(scan(args.state, data["duties"]), {d["id"]: d["title"] for d in data["duties"]})))


if __name__ == "__main__":
    main()
