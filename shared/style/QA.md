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
