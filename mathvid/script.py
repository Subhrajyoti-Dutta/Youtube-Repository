"""Parse a narration script into scenes, sentences, words and cues.

Format (`narration.md`):

    ## scene: intro_hook
    Two, [[two]]three, and [[five]]five are prime numbers.

    A new paragraph inside the same scene. [[pause 1.0]] After a long pause.

    ## scene: ch1_primes
    ...

* `## scene: <id>` starts a scene (ids must be valid Python identifiers).
* `[[name]]` is a cue: it fires at the moment the *next* word starts.
* `[[pause 1.2]]` inserts exactly that much silence.
* Lines starting with `>` or `<!--` are notes for humans and are not spoken.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

CUE_RE = re.compile(r"\[\[\s*([^\]]+?)\s*\]\]")
SENTENCE_END_RE = re.compile(r"(?<=[.!?])[\"')\]]*\s+")


@dataclass
class Token:
    text: str            # word as written (with punctuation)
    word: str            # normalized word used for matching
    punct: str           # trailing punctuation class: '', ',', ';', '.'
    cues: list[str] = field(default_factory=list)  # cues firing at this word


@dataclass
class Sentence:
    text: str                    # clean text sent to the TTS engine
    tokens: list[Token]
    pause_after: float           # silence after this sentence (seconds)
    para_end: bool = False
    explicit: bool = False       # pause written as [[pause N]] in the script


@dataclass
class SceneScript:
    id: str
    sentences: list[Sentence]


def normalize(w: str) -> str:
    return re.sub(r"[^0-9a-z']", "", w.lower().replace("\u2019", "'"))


def punct_class(w: str) -> str:
    w = w.rstrip("\"')]\u201d\u2019")
    if not w:
        return ""
    c = w[-1]
    if c in ".!?":
        return "."
    if c in ";:\u2014\u2013" or w.endswith("--"):
        return ";"
    if c == ",":
        return ","
    return ""


def _tokens(text: str) -> tuple[list[Token], list[str], list[tuple[int, float]]]:
    """Split text into tokens, attaching cues to the following word.

    Returns tokens, trailing cues (cues after the last word), and explicit
    pauses as (token_index_before_pause, seconds).
    """
    tokens: list[Token] = []
    pending: list[str] = []
    pauses: list[tuple[int, float]] = []
    pos = 0
    for m in CUE_RE.finditer(text + " "):
        for w in text[pos:m.start()].split():
            if normalize(w):
                tokens.append(Token(w, normalize(w), punct_class(w), pending))
                pending = []
        body = m.group(1)
        if body.startswith("pause"):
            pauses.append((len(tokens) - 1, float(body.split()[1])))
        else:
            pending.append(body)
        pos = m.end()
    for w in text[pos:].split():
        if normalize(w):
            tokens.append(Token(w, normalize(w), punct_class(w), pending))
            pending = []
    return tokens, pending, pauses


def parse(md: str, sentence_pause: float = 0.45, paragraph_pause: float = 0.8
          ) -> list[SceneScript]:
    scenes: list[SceneScript] = []
    cur: SceneScript | None = None
    paragraphs: list[str] = []

    def flush():
        if cur is None:
            return
        for para in paragraphs:
            _add_paragraph(cur, para, sentence_pause, paragraph_pause)
        paragraphs.clear()

    buf: list[str] = []
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)  # comments are never spoken
    for line in md.splitlines():
        s = line.strip()
        m = re.match(r"^##\s*scene:\s*([A-Za-z_]\w*)\s*$", s)
        if m:
            if buf:
                paragraphs.append(" ".join(buf)); buf = []
            flush()
            cur = SceneScript(m.group(1), [])
            scenes.append(cur)
            continue
        if s.startswith((">", "<!--", "#")):
            continue
        if not s:
            if buf:
                paragraphs.append(" ".join(buf)); buf = []
            continue
        buf.append(s)
    if buf:
        paragraphs.append(" ".join(buf))
    flush()
    ids = [s.id for s in scenes]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate scene ids in narration")
    return scenes


def _add_paragraph(scene: SceneScript, para: str, sp: float, pp: float) -> None:
    # Split on explicit pauses first, then on sentence ends.
    pieces = re.split(r"(\[\[\s*pause\s+[0-9.]+\s*\]\])", para)
    chunks: list[tuple[str, float | None]] = []
    for piece in pieces:
        m = re.match(r"\[\[\s*pause\s+([0-9.]+)\s*\]\]", piece)
        if m:
            if chunks:
                chunks[-1] = (chunks[-1][0], float(m.group(1)))
            continue
        for sent in SENTENCE_END_RE.split(piece.strip()):
            if sent.strip():
                chunks.append((sent.strip(), None))
    carry: list[str] = []
    for i, (sent, explicit) in enumerate(chunks):
        toks, trailing, _ = _tokens(sent)
        if carry and toks:
            toks[0].cues = carry + toks[0].cues
            carry = []
        if not toks:
            carry += trailing
            continue
        carry = trailing
        last = i == len(chunks) - 1
        pause = explicit if explicit is not None else (pp if last else sp)
        clean = " ".join(t.text for t in toks)
        scene.sentences.append(Sentence(clean, toks, pause, para_end=last,
                                        explicit=explicit is not None))
    if carry:
        raise ValueError(f"cue(s) {carry} at end of paragraph in scene "
                         f"{scene.id}: put cues before a word")


def chapter_list(md: str) -> list[tuple[int, str, list[str]]]:
    """(number, name, scene ids) for every `# chapter:` header, in order.
    Chapter 0 is the intro (the cold open)."""
    out: list[tuple[int, str, list[str]]] = []
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("# chapter:"):
            out.append((len(out), s.split(":", 1)[1].strip(), []))
        else:
            m = re.match(r"^##\s*scene:\s*([A-Za-z_]\w*)\s*$", s)
            if m and out:
                out[-1][2].append(m.group(1))
    return out


def title_id(n: int) -> str:
    """Scene id of the title card before chapter n."""
    return f"title_ch{n}"
