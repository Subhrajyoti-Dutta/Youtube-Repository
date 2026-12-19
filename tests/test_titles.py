"""Every heading is in title case (owner, 2026-12-18)."""
import re
from pathlib import Path

from mathvid.titlecase import is_title_case, title_case

REPO = Path(__file__).resolve().parents[1]
SCENES = sorted(REPO.glob("videos/*/scenes/*.py")) + sorted(REPO.glob("shared/*/scenes/*.py"))


def headings():
    for f in SCENES:
        s = f.read_text()
        for m in re.finditer(r'(?:headline|caption)\(\s*f?"([^"\n]*)"', s):
            yield f.name, m.group(1)
        m = re.search(r"CAPTIONS = \[(.*?)\]", s, re.S)
        if m:
            for k in re.finditer(r'"([^"]*)"', m.group(1)):
                yield f.name, k.group(1)
    for f in REPO.glob("videos/*/narration.md"):
        for m in re.finditer(r"^# chapter: (.*)$", f.read_text(), re.M):
            yield f.name, m.group(1)


def test_headings_are_title_case():
    bad = [(f, t, title_case(t)) for f, t in headings() if not is_title_case(t)]
    assert not bad, "\n".join(f"{f}: {t!r} -> {c!r}" for f, t, c in bad)


def test_title_case_rule():
    assert title_case("the Riemann hypothesis") == "The Riemann Hypothesis"
    assert title_case("News from 2026") == "News from 2026"
    assert title_case("Gauss's curve: a theorem") == "Gauss's Curve: A Theorem"
    assert title_case("THEOREM: one smooth way") == "THEOREM: One Smooth Way"
