# Visual style and continuity rules

The look comes from one place: `mathvid/theme.py`. Never hard-code colors,
fonts or stroke widths in a scene; use the theme.

## Look

- Dark background, a small fixed palette (see `theme.py`), one accent color per
  idea. The same mathematical object keeps the same color for the whole video
  (for example: primes are always `PRIME`, zeros are always `ZERO`).
- Calm, deliberate motion. Animations ease in and out; nothing flashes.
- Text on screen is short. The narration carries the words.

## Continuity

- Recurring objects (integers, graphs, vectors, equations) stay recognizably
  the same object across scene boundaries: same color, size, position, font.
- Scene boundaries are built from **anchors**: deterministic factory functions
  in `videos/<slug>/scenes/anchors.py`. The scene before a boundary ends in the
  anchor's state; the scene after starts from a fresh call of the same
  factory, with the same camera pose and the same theme.
- Splits, merges and fades across a boundary use explicit mappings (which
  piece becomes which), never implicit matching by name.
- Record the actual anchor state on both sides (`self.record_anchor(...)`);
  QA compares the recordings. Never use another render worker's live scene
  state, and never rely on matching names alone.

## Transitions

- Prefer meaningful object-to-object morphs when the math supports them.
- A smooth crossfade is allowed when no convincing morph exists.
- Never force a misleading morph. A match cut must not suggest that two things
  are mathematically equal when they are not.
- No gratuitous hard cuts. No object may pop in or vanish at a shot change:
  retire old labels first, then bring new content in with controlled opacity.
- Every transition is an explicit **motion window** (`self.motion_window(...)`)
  so QA can review it.

## Zooms

- Zoom with the camera frame (`MovingCameraScene`) or by scaling a group, but
  never both on the same objects.
- No duplicate geometry during a zoom (do not keep an unscaled copy behind a
  scaled one).
- Stroke widths must look right at the zoomed scale; use
  `theme.stroke_for_zoom(...)` or scale strokes with the group.
