# Channel preferences (read before every task)

This file is the single source of truth for what the channel owner wants.
Every video project and every task must read it first (see `CLAUDE.md`).
Update it whenever the owner gives feedback or changes their mind, and add a
dated line to `FEEDBACK_LOG.md` explaining the change.

## The channel

- A math channel in the spirit of 3Blue1Brown: Manim animations, visual
  intuition first. Original look and voice, not a copy.
- The videos must be very good. The animations must be good enough that people
  subscribe.
- Audience: curious general viewers. Pop science, **not** a documentary and
  **not** a lecture.

## Length and format

- About 30 minutes is the ceiling for now (new channel). Much longer asks too
  much of viewers. For the Riemann video the owner chose ~28 minutes over a
  tighter ~21 (2026-12-17): fill the time with prediction moments, gentle
  on-ramps and short asides, not with harder material.
- Planning length: the channel voice speaks about 165 words per minute
  including the pipeline's pauses, so ~28 minutes is about 4,400 words.
- Standalone videos only. No "Part 1 / Part 2", no interconnected series.
  Callbacks to earlier videos ("we saw this in the video on ...") are fine.
- Structure:
  1. **Hook intro**: why people care, what is at stake, a question.
  2. **Chapter 1 ... Chapter N**: each chapter builds intuition one step at a
     time.
  3. **The complete picture** at the end, assembled from what the viewer has
     already understood.
  4. **Shared outro** (same for every video, in `shared/outro/`): a warm
     invitation to subscribe and to watch other videos if still curious.

## Difficulty (most important lesson, see LESSONS.md)

- Keep it accessible. Never make it difficult.
- A viewer with high-school math must be able to follow every chapter.
- If a master's student in statistics would need to stop and work through
  the math, it is too hard. Cut it or replace it with a picture.
- One new idea at a time. Every new idea is earned by a question the viewer
  already wants answered.
- Formulas are allowed only after the picture has made them obvious, and only
  if they add something. Prefer words and pictures to symbols.

## Teaching style

- Discovery-led: motivate with a question, show a concrete example, let the
  viewer predict ("pause and guess...") before revealing.
- Reveal relationships through continuous transformations first, then name
  them, then (only if needed) give notation and precise conditions.
- Concrete numbers before general statements.

## Animation density and on-screen text (owner feedback, 2026-12-17)

- Something meaningful must be moving or changing on screen almost all the
  time. No stagnant stretches where only a number line sits there. QA flags
  any stretch over 2.5 s with no visible change (`mathvid qa`).
- Use more on-screen text: short captions that name what is happening
  (a few words, never paragraphs).
- Build-ups must be real animations: things grow, rise, morph and travel.
  Example of what was not good enough: the staircase appearing via a moving
  marker. A step should visibly rise out of its prime.
- Axis numbers must be small and unobtrusive (see `theme.AXIS_LABEL_SIZE`);
  label only a few ticks.
- When a person is mentioned, show their name on screen (and a portrait if
  one is available and public domain).
- Images: whenever a real image (portrait, photo, manuscript page) would be
  better than a drawn stand-in, ask the owner. They will supply it. Store it in
  `videos/<slug>/assets/` and note its source.

## Mathematical honesty

- Verify every mathematical claim and every numerical visualization against
  reliable sources and reproducible calculations (`videos/<slug>/math/`).
- Always say clearly which kind of statement something is: **theorem**
  (proved), **conjecture** (believed, unproved), **numerical evidence**
  (checked by computer up to some bound), or **illustration** (a picture
  that is not to scale or simplified). Say it in the narration, and tag it
  in `research/claims.md`.
- Mathematical calculations live in `math/` and are independent of the
  animation code. Scenes only read the data files they produce.

## Narration

- Edge TTS (free), one consistent voice for the channel (see
  `shared/style/VOICE.md`).
- Pauses must sound natural. Edge TTS sometimes pauses in the wrong place
  (example: "2, 3 and 5 are prime numbers" came out as "2-3 ... and 5").
  The pipeline checks every word gap automatically and repairs it
  (`mathvid narrate`). The owner should not have to watch the whole video to
  find these.
- Word-level timestamp transcription (ASR) does **not** work for this: it
  hallucinated problems and missed real ones. Do not use it.

## Sync

- Animation must match narration exactly. When the narrator says "3", the 3
  appears at that moment, not before or after. Use cue markers in the script
  (`[[name]]`) and `SyncedScene.at(...)`; QA checks every cue to within one
  frame.

## Rendering

- Drafts/previews: 480p, 30 fps.
- Final (only at the very end): 4K (3840x2160), 60 fps, 16:9.
- Constant frame rate everywhere.
- Scenes render in parallel; the narration audio is the master clock.

## Workflow (in this order)

1. Research  2. Script  3. Storyboard  4. Narration  5. Alignment
6. Animation  7. QA  8. Assembly  9. Publishing

- Get the owner's sign-off on the script and on the storyboard before moving
  on. Approving infrastructure is not approving content.

## Working with the owner

- Keep token use reasonable: no needless re-reads, no huge outputs.
- Ask before pushing to `main`; work on a branch and open a PR.
