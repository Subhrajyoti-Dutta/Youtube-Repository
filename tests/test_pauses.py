import numpy as np

from mathvid import narrate, pauses
from mathvid.script import parse

import fake_tts

TEXT = "Two, three, and five are prime numbers."


def tokens(text=TEXT):
    return parse("## scene: s\n" + text)[0].sentences[0].tokens


def run(clip, synth=None):
    toks = tokens()
    synth = synth or (lambda t: clip)
    return narrate.render_sentence(toks, synth, {})


def gap_after(r, toks, i):
    db = pauses.audio.rms_db(r.x)
    floor = pauses._silence_floor(r.x)
    e, s = r.times[i][1], r.times[i + 1][0]
    return pauses._longest_silence(db, floor, e - 0.04, s + 0.04)[0]


def test_clean_sentence_has_no_issues():
    r = run(fake_tts.make(TEXT))
    assert r.issues == []


def test_the_owners_example_is_detected_and_fixed():
    # No pause after "Two," (words touch, with only a brief quiet dip) and a
    # long pause after "and", where there is no punctuation.
    clip = fake_tts.make(TEXT, gaps={0: 0.0, 2: 0.6}, dips={0: True})
    r = run(clip)
    found = {(g.after, g.status, g.action) for g in r.issues}
    assert ("Two,", "too_short", "inserted") in found
    assert ("and", "too_long", "trimmed") in found
    toks = tokens()
    assert 0.15 <= gap_after(r, toks, 0) <= 0.3
    assert gap_after(r, toks, 2) <= 0.15


def test_slurred_words_are_resynthesized_in_two_halves():
    bad = fake_tts.make(TEXT, gaps={0: 0.0})  # no dip at all: cannot cut
    synth = lambda t: bad if t == TEXT else fake_tts.make(t)
    r = run(bad, synth)
    g = [g for g in r.issues if g.after == "Two,"][0]
    assert g.action == "resynth"
    assert 0.15 <= gap_after(r, tokens(), 0) <= 0.3


def test_word_times_follow_the_edits():
    clip = fake_tts.make(TEXT, gaps={2: 0.6})
    r = run(clip)
    # Every word time must still sit on loud audio after trimming.
    db = pauses.audio.rms_db(r.x)
    for s, e in r.times:
        mid = int(((s + e) / 2) / pauses.HOP)
        assert db[mid] > -30
