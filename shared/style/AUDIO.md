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
- **Swells:** only when the narrator is silent for 2.5 s or more
  (`swell_min_gap` in video.toml [music]). The music waits 0.4 s after the
  last word, rises over 0.8 s (cosine) to 125 % of its normal level
  (normal = 10 LU below the voice; 125 % = +1.9 dB), holds, starts falling
  0.6 s before the next word and is back down 0.1 s before it. A gap too
  short for that whole shape gets no swell. Shorter pauses (sentence ends,
  the 1-1.5 s absorb pauses) leave the music still at its ducked level:
  short swells are jarring (owner, 2026-12-17).
- Speech times come from the TTS word timings (`build/timeline.json`), the
  same timings used for sync and subtitles. No speech recognition.
- Crossfade 3 s between tracks; fade in 2 s at the start, out 3 s at the end.
- Final mix: about -14 LUFS integrated, peaks below -1 dBTP.

## Narrator pauses

- Like 3Blue1Brown, the narrator sometimes stops so the viewer can absorb:
  after a key reveal, after a striking number, after a question to the viewer.
  Only where it matters: about one per minute at most. Written in the script
  as `[[pause 1.0]]` (0.8-1.5 s). The music stays still in these short pauses.
- Keep gentle motion on screen during a pause (QA flags stills over 2.5 s).

## Checking

`mathvid preview` / `assemble` write `<name>_audio.json` next to the video with:
voice loudness, music loudness under speech and in gaps, final loudness and
peak. Expect music under speech about 20 LU below the voice.
