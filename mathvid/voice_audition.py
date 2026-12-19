"""ElevenLabs voice audition: one real script passage, read by each candidate voice.

    python -m mathvid.voice_audition [--out DIR] [--only NAME ...]

Used to pick the channel's ElevenLabs narrator (owner, 2026-12-19). The
passage is taken from the Riemann video's narration.md and goes through the
same pronunciation respellings as the real pipeline
(shared/style/pronunciation.toml), so names such as Riemann, Alpöge and
Dirichlet are tested the way the revoice will say them. `[[pause N]]` becomes
an ElevenLabs `<break time="Ns"/>` (3 s is ElevenLabs' maximum).

The API key comes from ELEVENLABS_API_KEY, else from the file
~/.config/elevenlabs/api_key (outside the repository, never committed). In a
cloud session the key is a network secret for api.elevenlabs.io and the proxy
adds it, so a placeholder is sent instead.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import requests

from .project import _names

API = "https://api.elevenlabs.io/v1"
MODEL = "eleven_multilingual_v2"  # supports <break>; best long-form quality

# Real lines from videos/riemann-hypothesis/narration.md (cold open and the
# 2026 news), with one deliberate 3 s pause and three hard names.
PASSAGE = (
    "In [[year]]1859, a German mathematician named [[riemann]]Bernhard Riemann wrote an "
    "[[paper]]eight page paper about counting primes. Buried in the middle of it was "
    "[[sentence]]a single sentence. He said a certain statement was [[likely]]\"very likely\" "
    "true, and that he had [[aside]]set it aside after a few quick attempts to prove it. "
    "[[later]]For more than a hundred and sixty years, [[unproved]]nobody could prove it. "
    "[[pause 3.0]] It is called [[rh]]the Riemann hypothesis. [[pause 1.0]] "
    "In [[nov]]November 2026, mathematician [[alpoge]]Levent Alpöge, working with "
    "Anthropic's AI [[claude]]Claude, posted a proof of the Riemann hypothesis and of its "
    "[[cousin]]cousin for Dirichlet L-functions. For now the honest label is: "
    "[[claimed]]claimed, [[machine]]machine-checked, [[notyet]]not yet understood."
)

# Candidates: (file name, voice id, why it is on the list). Library voices
# need a paid plan for API use; the defaults (Brian, George) work on any plan.
VOICES = [
    ("brian", "nPczCjzI2devNBz1zQrb", "default voice: deep, middle-aged American narrator"),
    ("harrison_gale", "fCxG8OHm4STbIsWe4aT9", "library: deep, velvety, resonant baritone"),
    ("john_doe_gentle", "iLzHtPh0bW6RGWRG0Xo5", "library: gentle, calm, middle-aged American"),
    ("rick", "gH0FtojCFMVtbsyAwEpk", "library: warm, low, slightly rough storyteller"),
    ("nathaniel", "7S3KNdLDL7aRgBVRQb1z", "library: deep, rich, mature British"),
    ("george", "JBFqnCBsd6RMkjVDRZzb", "default voice: warm British narrator"),
]

SETTINGS = {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}


def tts_text(script: str) -> str:
    """Script markup -> text for ElevenLabs: breaks, no cue markers, respelled names."""
    text = re.sub(r"\[\[pause ([\d.]+)\]\]",
                  lambda m: f'<break time="{min(float(m.group(1)), 3.0):.1f}s" />', script)
    text = re.sub(r"\[\[[^\]]+\]\]", "", text)
    for written, said in sorted(_names().items(), key=lambda kv: -len(kv[0])):
        text = re.sub(rf"(?<!\w){re.escape(written)}(?!\w)", said, text, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", text).strip()


def _session() -> requests.Session:
    s = requests.Session()
    key = os.environ.get("ELEVENLABS_API_KEY")
    f = Path.home() / ".config" / "elevenlabs" / "api_key"
    if not key and f.exists():
        key = f.read_text().strip()
    s.headers["xi-api-key"] = key or "placeholder-added-by-proxy"
    return s


def _add_library_voice(s: requests.Session, name: str, voice_id: str) -> bool:
    """Add a Voice Library voice to the account so the API can use it."""
    r = s.get(f"{API}/shared-voices", params={"search": name.replace("_", " "), "page_size": 50})
    if not r.ok:
        return False
    for v in r.json().get("voices", []):
        if v.get("voice_id") == voice_id:
            a = s.post(f"{API}/voices/add/{v['public_owner_id']}/{voice_id}",
                       json={"new_name": v.get("name", name)})
            return a.ok
    return False


def synth(s: requests.Session, name: str, voice_id: str, text: str, out: Path) -> str:
    body = {"text": text, "model_id": MODEL, "voice_settings": SETTINGS}
    url = f"{API}/text-to-speech/{voice_id}?output_format=mp3_44100_192"
    r = s.post(url, json=body)
    if r.status_code in (400, 404) and _add_library_voice(s, name, voice_id):
        r = s.post(url, json=body)
    if not r.ok:
        return f"FAILED {r.status_code}: {r.text[:300]}"
    out.write_bytes(r.content)
    return f"ok, {len(r.content) // 1024} KB"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/voice_audition")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    text = tts_text(PASSAGE)
    (out / "passage.txt").write_text(text + "\n")
    print(f"{len(text)} characters per voice\n{text}\n")
    s = _session()
    results = {}
    for name, vid, why in VOICES:
        if a.only and name not in a.only:
            continue
        results[name] = synth(s, name, vid, text, out / f"{name}.mp3")
        print(f"{name:16} {results[name]}   ({why})")
    (out / "results.json").write_text(json.dumps(results, indent=2))
    return 0 if all(v.startswith("ok") for v in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
