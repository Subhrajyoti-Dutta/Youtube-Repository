"""End-to-end: fake narration -> parallel render -> QA -> assembly."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from mathvid import assemble, narrate, qa, render
from mathvid.project import load

import fake_tts

DEMO = Path(__file__).parent / "demo_video"


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_pipeline(tmp_path):
    d = tmp_path / "demo"
    shutil.copytree(DEMO, d)
    v = load(d)
    tl = narrate.build(v, synth=fake_tts.make)
    assert set(tl["scenes"][0]["cues"]) == {"three", "five"}
    for s in tl["scenes"]:
        assert abs(s["duration"] * 30 - round(s["duration"] * 30)) < 1e-4
    assert render.main(str(d), "draft", jobs=2)
    assert qa.main(str(d), "draft"), (d / "build/draft/qa/report.md").read_text()
    out = assemble.main(str(d), "draft")
    p = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json",
         str(out)], capture_output=True, text=True).stdout)
    assert abs(float(p["format"]["duration"]) - tl["total"]) < 0.1
