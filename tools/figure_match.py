"""Match the figures in a rule's value against source text (BUILD_BOARD.md [rule-renewal-2026-12]).

This is an aid for a human reader, not a legal reading. It finds numbers in digits,
words ('seventyfive lakh'), lakh and crore forms ('1.5 crore' = 'one crore and fifty lakh'
= '1,50,00,000'). A figure never matches inside a longer number (75 is not in 1975).
"""
import re

ONES = {w: i for i, w in enumerate(
    'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen '
    'sixteen seventeen eighteen nineteen'.split())}
TENS = {w: 10 * i for i, w in enumerate('_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()) if w != '_'}
SCALE = {'hundred': 100, 'thousand': 1000, 'lakh': 100000, 'lakhs': 100000, 'crore': 10000000, 'crores': 10000000}
MULT = {'thousand': 1000, 'lakh': 100000, 'lakhs': 100000, 'crore': 10000000, 'crores': 10000000}
NUM = r'\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?'
DIGITS = re.compile(r'(?<![\d.,])(' + NUM + r')(?:\s*(thousand|lakhs?|crores?))?(?![\d]|\.\d|,\d)', re.I)


def _word_value(token):
    """Value of one number word, including joined tens-units like 'seventyfive', else None."""
    if token in ONES:
        return ONES[token]
    if token in TENS:
        return TENS[token]
    for tens, base in TENS.items():
        if token.startswith(tens) and token[len(tens):] in ONES and 0 < ONES[token[len(tens):]] < 10:
            return base + ONES[token[len(tens):]]
    return None


def word_numbers(text):
    """Values spelled in words, summing 'one crore and fifty lakh' style phrases."""
    tokens = re.findall(r"[a-z]+|[^a-z\s]", text.lower().replace('-', ' '))
    found, i = set(), 0
    while i < len(tokens):
        total = current = 0
        used, j, last_scale = False, i, None
        while j < len(tokens):
            t = tokens[j]
            v = _word_value(t)
            if v is not None:
                current += v
                used = True
            elif t in SCALE:
                if not used and not current:
                    break
                if t == 'hundred':
                    current = (current or 1) * 100
                else:
                    total += (current or 1) * SCALE[t]
                    current = 0
                last_scale = t
                used = True
            elif t == 'and' and used and j + 1 < len(tokens) and (
                    _word_value(tokens[j + 1]) is not None or tokens[j + 1] in SCALE):
                pass
            else:
                break
            j += 1
        if used and j > i:
            value = total + current
            if value:
                found.add(float(value))
            i = j
        else:
            i += 1
    return found


def digit_numbers(text):
    found = set()
    for m in DIGITS.finditer(text):
        n = float(m.group(1).replace(',', ''))
        found.add(n * MULT[m.group(2).lower()] if m.group(2) else n)
    return found


def figures(value):
    """Numbers stated in a rule value, scaled for lakh, crore and thousand."""
    return sorted({n for n in digit_numbers(str(value))})


def source_numbers(text):
    return digit_numbers(text) | word_numbers(text)


def match_report(value, source_text):
    """Return (matched, missing) figure lists for a rule value against fetched source text."""
    have = source_numbers(source_text)
    matched, missing = [], []
    for n in figures(value):
        (matched if n in have else missing).append(n)
    return matched, missing
