"""Bring a founder's own words closer to the words this code knows.

It handles everyday Hindi, Hinglish and Marathi from onboarding/hindi_words.txt and small spelling
mistakes. For any other language the AI writes the request in plain English and keeps the founder's
words beside it. This never changes what is recorded.
"""
import difflib
from functools import lru_cache
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
# Letters and the marks that Indian scripts put on them.
TOKEN = re.compile(r"[a-z0-9]+|[\u0900-\u0d7f\u200c\u200d]+", re.I)


@lru_cache(maxsize=1)
def dictionary():
    found = {}
    for line in (ROOT / "onboarding/hindi_words.txt").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            english, others = line.split(":", 1)
            for word in others.split():
                found.setdefault(word.casefold(), []).append(english.strip())
    return found


def tokens(text):
    return TOKEN.findall(text.casefold())


def english(text):
    """The same words, with the English beside every word the list knows."""
    known = dictionary()
    out = []
    for word in tokens(text):
        out.append(word)
        out += known.get(word, [])
    return " ".join(out)


def nearest(word, vocabulary):
    """The one known word this is a misspelling of, or None. Short words are never guessed."""
    if len(word) < 6 or not word.isascii() or word in vocabulary:
        return None
    close = difflib.get_close_matches(word, [v for v in vocabulary if v[0] == word[0]], n=1, cutoff=0.84)
    return close[0] if close else None
