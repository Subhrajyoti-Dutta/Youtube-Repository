# Math video pipeline

A reusable production pipeline for a pop-science math YouTube channel, built on
[Manim](https://www.manim.community/) and free Edge TTS narration. The
repository holds many videos over time; each video lives in `videos/<slug>/`.

**Read first:** [`CLAUDE.md`](CLAUDE.md) and
[`shared/preferences/`](shared/preferences/) (preferences, lessons learned,
feedback log). Every video and every task starts there.

## Layout

```
shared/
  preferences/   PREFERENCES.md, LESSONS.md, FEEDBACK_LOG.md  (read before every task)
  style/         VISUAL_STYLE.md, QA.md, VOICE.md, voice.toml
  outro/         the shared outro (narration + scene), appended to every video
mathvid/         the pipeline (Python package)
  theme.py       the one central theme
  script.py      narration script format: scenes, cues [[name]], [[pause 1.2]]
  tts.py         Edge TTS with exact per-word timings, cached per sentence
  pauses.py      detects and repairs unnatural pauses (no speech recognition)
  narrate.py     master audio + timeline.json + pause report + review clips
  synced.py      SyncedScene: animations driven by the narration clock
  anchors.py     deterministic boundary compositions + state snapshots
  render.py      parallel rendering, one process per scene
  qa.py          frame counts, CFR, sync, boundary pairs, motion contact sheets
  assemble.py    scenes + audio (+ outro) -> one constant-frame-rate video
  publish.py     description with chapter timestamps and sources
videos/
  _template/     copy this to start a new video
tests/           unit tests + an end-to-end pipeline test (no network needed)
```

## Setup

```bash
# System: ffmpeg, a LaTeX distribution (for MathTex), Cairo/Pango dev headers.
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q tests
```

## Making a video

```bash
cp -r videos/_template videos/my-video
# 1-3: research/, narration.md, storyboard.md  (owner signs off on script + storyboard)
python -m mathvid verify   videos/my-video    # run math/ checks, write data/*.json
python -m mathvid narrate  videos/my-video    # 4-5: audio, pause repair, timeline
python -m mathvid render   videos/my-video    # 6: draft 480p30, all scenes in parallel
python -m mathvid qa       videos/my-video    # 7: automated QA + review images/clips
python -m mathvid all      shared/outro       # build the shared outro once per quality
python -m mathvid assemble videos/my-video    # 8
python -m mathvid publish  videos/my-video    # 9: description + chapters
# Final: add --quality final (4K, 60 fps) to render, qa and assemble.
```

## How sync works

The narration audio is the master clock. `narrate` synthesizes each sentence
separately with Edge TTS, which reports the exact start and end of every word.
A cue `[[three]]` in the script is the start time of the word after it. Scene
durations are padded to whole frames at both 30 and 60 fps, so scenes can be
rendered independently in parallel and still line up exactly with the audio.
Inside a scene, `self.at("three", FadeIn(three))` starts the animation on that
frame, and the scene counts time in whole frames so nothing drifts.

## How the pause checker works

See the docstring of [`mathvid/pauses.py`](mathvid/pauses.py). In short: every
gap between words is measured both from Edge TTS's own word timings and from
the real silence in the waveform, and compared with what the punctuation says
it should be. Only when both measurements agree is it called a problem. It is
then repaired (cut, insert silence, or re-synthesize the sentence in two
halves) and re-checked. `build/audio/pause_report.md` lists every spot and
`review_clips.wav` lets you listen to only those spots.
