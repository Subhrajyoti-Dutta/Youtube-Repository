"""Title case for every heading (owner, 2026-12-18: "the Riemann hypothesis
title had H from the hypothesis as lowercase").

Rule (Chicago style): capitalise the first and last word, the first word after
a colon, and every other word except short articles, conjunctions and
prepositions. Words already containing capitals or digits (THEOREM, AI, 1,000,
iPhone) are left as they are. Headlines, chapter cards, recap captions and the
outro use it; body labels stay in sentence case.
"""
from __future__ import annotations

import re

SMALL = {"a", "an", "the", "and", "but", "or", "nor", "for", "so", "yet", "as", "at", "by", "in",
         "of", "off", "on", "per", "to", "via", "vs", "from", "into", "onto", "with", "than"}   # ("up" is usually an adverb in our text: capitalised)
_WORD = re.compile(r"[A-Za-z][A-Za-z'’]*")


def _cap(w: str) -> str:
    return w[0].upper() + w[1:]


def title_case(text: str) -> str:
    tokens = re.split(r"(\s+)", text)
    # Every non-space token counts for "first" and "last" (so "from" in
    # "News from 2026" is not the last word), but only words are changed.
    words = [i for i, t in enumerate(tokens) if t.strip() and re.search(r"[A-Za-z0-9]", t)]
    out = list(tokens)
    for k, i in enumerate(words):
        tok = tokens[i]
        m = _WORD.search(tok)
        if m is None:
            continue
        w = m.group(0)
        first, last = k == 0, k == len(words) - 1
        # The first word after a colon, a full stop or a question mark starts a new phrase.
        prev = tokens[words[k - 1]] if k else ""
        new_phrase = first or bool(re.search(r"[:.?!]\W*$", prev))
        if any(c.isupper() for c in w) or any(c.isdigit() for c in tok) or "{" in tok:
            continue
        if w.lower() in SMALL and not (new_phrase or last):
            nw = w.lower()
        else:
            nw = "-".join(_cap(p) if p else p for p in w.split("-"))
        out[i] = tok[:m.start()] + nw + tok[m.end():]
    res = "".join(out)
    for a, b in PHRASAL:
        res = res.replace(a, b)
    return res


# Phrasal verbs whose particle is an adverb, not a preposition: capitalised.
PHRASAL = [("Feed in", "Feed In"), ("Bunch up", "Bunch Up")]


def is_title_case(text: str) -> bool:
    return title_case(text) == text
