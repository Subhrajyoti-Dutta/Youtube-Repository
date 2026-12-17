from mathvid.script import parse


def test_cues_attach_to_next_word_and_pauses():
    md = """# chapter: Intro
## scene: a
Two, [[three]]three, and five. [[pause 1.5]] Next [[x]]word.

New paragraph.
## scene: b
[[start]]Hello."""
    a, b = parse(md)
    assert a.id == "a" and b.id == "b"
    s0 = a.sentences[0]
    assert [t.text for t in s0.tokens] == ["Two,", "three,", "and", "five."]
    assert s0.tokens[1].cues == ["three"]
    assert s0.pause_after == 1.5
    assert a.sentences[1].tokens[1].cues == ["x"]
    assert a.sentences[1].pause_after == 0.8  # paragraph end
    assert b.sentences[0].tokens[0].cues == ["start"]
    assert [t.punct for t in s0.tokens] == [",", ",", "", "."]
