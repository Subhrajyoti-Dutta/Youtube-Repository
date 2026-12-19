# Quality assurance rules

`python -m mathvid qa videos/<slug>` runs the automated checks and writes a
report to `videos/<slug>/build/<quality>/qa/`. A human (or Claude) then looks
at the images and clips it produces. Never claim continuity from planning data
alone: only rendered frames count.

## Automated checks

1. **Frame count and frame rate.** Every scene file has exactly the number of
   frames the timeline asks for, at a constant frame rate.
2. **Sync.** Every cue that a scene acted on started within one frame of the
   word in the narration.
3. **Boundaries.** For each adjacent pair of scenes, the last decoded frame of
   one is compared with the first decoded frame of the next (pixel difference),
   and the recorded anchor states on both sides are compared (positions, sizes,
   colors, camera pose). A side-by-side image is saved for review.
4. **Motion windows.** For each registered motion window, frames are sampled
   across the whole motion (not only the ends) into a contact sheet, and a
   full-speed clip with the narration is cut for playback review.

## Human review (required before assembly)

- Look at every boundary pair image and every motion contact sheet.
- Watch every motion clip at full speed with sound.
- Listen to `audio/review_clips.wav` (only the narration spots that the pause
  checker repaired or could not repair).

## Review checklist (every version, every scene; owner, 2026-12-17)

Review like your job depends on it: find what is wrong, then look for what
could be better and improve it before sending. Look at full-size frames
(at every cue + 1 s and the first and last frame) and at a 640x360
downscale (phone size).

1. **Axis ticks vs numbers**: every tick has its number exactly under/beside
   it and vice versa (draw both from one list: `mathvid/components.py`;
   `tests/test_axes.py`).
2. **Alignment and centering**: headlines centered on the headline line;
   columns and rows line up; groups centered in their slot.
3. **Spacing**: the same gaps for the same relationships (label to object,
   line to line); nothing cramped, nothing floating far away.
4. **Overlaps**: no text over lines, curves, other text or the subtitle zone.
5. **Text sizes and hierarchy**: headline > labels > tick numbers; nothing
   too small to read on a phone.
6. **Colour meaning**: primes yellow, Gauss's curve blue, errors orange,
   the Riemann-hypothesis boundary purple, coins green, "imagined" red.
   One colour, one meaning, everywhere.
7. **Motion**: smooth; no stops, jerks, pops or sudden swaps; no still
   stretch over 2.5 s.
8. **Sync**: each visual change lands on the word that names it.
9. **Math**: every number on screen is checked against data/ or a source.
10. **Phone readability**: check the 640x360 downscale.
11. **Subtitles**: timing and line breaks (no orphan words, two lines max).
12. **Audio**: voice level, music ducking, swells only in long silences.
13. **First and last frame of every scene**: clean, and matching across cuts.
14. **One improvement per scene**: write down one concrete improvement made
    beyond fixing bugs.
