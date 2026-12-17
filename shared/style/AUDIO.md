# Audio: narration and background music

Code: `mathvid/music.py` (mixing), settings in each video's `video.toml [music]`.
Music files and their licence: `shared/music/SOURCES.md` (Chris Zabriskie,
"Cylinders", CC BY 4.0; the credit is added to the YouTube description by
`mathvid publish`).

## Owner's rules (2026-12-17)

- Background music under the whole video, from the owner's five tracks:
  Cylinder One, Two, Five, Nine, Three.
- **Order:** the intro opens with the most curious-sounding track
  (`intro`); the rest follow in a shuffled order (`seed`, so every render is
  the same). Change `intro` or `seed` in video.toml to override.
  Riemann video: Cylinder One opens it (brightest of the five, plucky, starts
  quietly and builds), then Three, Five, Two, Nine.
- **Ducking:** while the narrator speaks, the music sits about 20 LU below the
  voice.
- **Gaps:** when the narrator is silent for 1 s or more, the music rises to
  125 % of its normal level (normal = 10 LU below the voice; 125 % = +1.9 dB),
  with 0.3 s smooth ramps, and is fully ducked again 0.1 s before the next word.
- Speech times come from the TTS word timings (`build/timeline.json`), the
  same timings used for sync and subtitles. No speech recognition.
- Crossfade 3 s between tracks; fade in 2 s at the start, out 3 s at the end.
- Final mix: about -14 LUFS integrated, peaks below -1 dBTP.

## Narrator pauses

- Like 3Blue1Brown, the narrator sometimes stops so the viewer can absorb:
  after a key reveal, after a striking number, after a question to the viewer.
  Only where it matters: about one per minute at most. Written in the script
  as `[[pause 1.0]]` (0.8-1.5 s). The music swells a little in these pauses.
- Keep gentle motion on screen during a pause (QA flags stills over 2.5 s).

## Checking

`mathvid preview` / `assemble` write `<name>_audio.json` next to the video with:
voice loudness, music loudness under speech and in gaps, final loudness and
peak. Expect music under speech about 20 LU below the voice.
