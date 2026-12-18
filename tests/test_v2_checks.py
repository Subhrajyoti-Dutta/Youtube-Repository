"""Checks added for v2 (2026-12-18): pronunciation respelling, the voice-jump
detector and the overlap finder."""
import numpy as np
from manim import Scene, Text, VGroup

from mathvid import overlap, voicecheck
from mathvid.narrate import spoken_words
from mathvid.script import Token


def toks(text):
    return [Token(text=w, word=w.lower().strip(".,"), punct="") for w in text.split()]


def test_names_respelled_word_for_word():
    pron = {"Lebesgue": "Luh-beg", "de la Vallée Poussin": "duh lah Vahlay Poossan"}
    out = spoken_words(toks("Lebesgue's idea, and de la Vallee Poussin."), pron)
    assert out[0] == "Luh-beg's"
    assert out[3:] == ["duh", "lah", "Vahlay", "Poossan."]


def test_unknown_words_unchanged():
    t = toks("Riemann wrote one sentence.")
    assert spoken_words(t, {}) == [x.text for x in t]


def _rows(n=40, seed=1):
    rng = np.random.default_rng(seed)
    return [{"f0": 125 + rng.normal(0, 3), "spread": 4 + rng.normal(0, 0.3), "rate": 2.6 + rng.normal(0, 0.1),
             "timbre": list(rng.normal(0, 0.2, 12)), "words": 10, "text": f"sentence {i}."} for i in range(n)]


def test_voice_jump_flagged_when_several_measures_jump():
    rows = _rows()
    rows[7].update(f0=170.0, timbre=list(np.full(12, 3.0)))
    flagged = [r["text"] for r, _ in voicecheck.outliers(rows)]
    assert flagged == ["sentence 7."]


def test_rising_question_alone_is_fine():
    rows = _rows()
    rows[3].update(f0=175.0, text="Why on earth would that happen?")
    assert voicecheck.outliers(rows) == []


def test_overlap_finder():
    s = Scene()
    a = Text("21.300").move_to([0, 0, 0])
    b = Text("never stops").move_to([0.1, 0, 0])
    s.add(VGroup(a, b))
    assert overlap.find(s)
    b.move_to([4, 2, 0])
    assert not overlap.find(s)
