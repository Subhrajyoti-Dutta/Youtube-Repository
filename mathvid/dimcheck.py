"""Text that is dimmed for staging must be lit again when it is discussed
(owner, 2026-12-18: the Dedekind zeta node stayed dim the whole time).

After every animation SyncedScene calls `track`; at the end `report` lists
every piece of text that was on screen for a while but never reached full
brightness. QA fails it when the narration of that scene names it.
"""
from __future__ import annotations

FULL = 0.75        # brighter than this counts as lit
MIN_SECONDS = 1.5  # shorter visits (a fade passing through) are ignored


def _label(m) -> str | None:
    t = getattr(m, "text", None)
    if isinstance(t, str) and t.strip():
        return t.strip()
    t = getattr(m, "tex_string", None)
    if isinstance(t, str) and t.strip():
        return t.strip()
    return None


def _brightness(m) -> float:
    best = 0.0
    for x in m.get_family():
        if len(getattr(x, "points", [])):
            try:
                best = max(best, float(x.get_fill_opacity()), float(x.get_stroke_opacity()) if x.get_stroke_width() > 0 else 0.0)
            except Exception:
                pass
    return best


def _texts(scene):
    seen = set()
    for top in scene.mobjects:
        for m in top.get_family():
            if id(m) in seen:
                continue
            lab = _label(m)
            if lab is not None:
                seen.add(id(m))
                for x in m.get_family():
                    seen.add(id(x))
                yield m, lab


def track(scene, now: float) -> None:
    st = scene.__dict__.setdefault("_dim", {})
    for m, lab in _texts(scene):
        b = _brightness(m)
        r = st.get(id(m))
        if r is None:
            st[id(m)] = {"text": lab, "max": b, "first": now, "last": now}
        else:
            r["max"] = max(r["max"], b)
            r["last"] = now


def report(scene) -> list[dict]:
    out = []
    for r in scene.__dict__.get("_dim", {}).values():
        if r["max"] < FULL and r["last"] - r["first"] >= MIN_SECONDS and r["max"] > 0.02:
            out.append({"text": r["text"], "max": round(r["max"], 2), "start": round(r["first"], 2),
                        "end": round(r["last"], 2)})
    return out
