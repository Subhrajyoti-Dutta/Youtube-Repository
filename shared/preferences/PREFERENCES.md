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
- On-screen text: real subtitles of the narration (the spoken words, not
  paraphrased captions), small, one line, in the channel font, burned in at
  assembly (`mathvid/subtitles.py`; an .srt is written for YouTube too).
  Paraphrased caption lines are off (`theme.CAPTIONS = False`). Short labels
  and one headline at a time are still welcome where they name something.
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

- Drafts/previews: 480p, 30 fps (owner, 2026-12-17), encoded crisply (CRF 16).
- Final (only at the very end): 4K (3840x2160), 60 fps, 16:9; `[render] final`
  in video.toml can switch to 1440p60.
- "Zero compression, maximum quality" (owner, 2026-12-17): scene files are
  lossless (H.264 qp 0, 4:4:4); there is exactly one lossy encode, at
  assembly: H.264 High 4:2:0, CRF 12 (final) / 16 (draft), preset slow,
  AAC 320k, +faststart. Truly lossless finals are not used for YouTube
  (compatibility); CRF 12 is visually lossless after YouTube's re-encode.
- 8 scene renders in parallel (owner: 16 cores), longest first; scenes whose
  inputs did not change are not rendered again (render_manifest.json).
- Constant frame rate everywhere.
- The narration audio is the master clock.
- **Render only on the owner's laptop** (Fedora, 16 cores; repo at
  ~/Code/Youtube_Videos, venv .venv). Never render in the cloud (owner,
  2026-12-17). The owner does not want to run commands: Claude runs them.

## Background music and pauses (owner, 2026-12-17)

- Background music from the owner's five tracks (Chris Zabriskie,
  "Cylinders": One, Two, Five, Nine, Three), in a randomized order. The intro
  opens with the most curious-sounding track.
- Music is turned down while the narrator speaks. It rises to 125 % only in
  long silences (2.5 s or more), with slow, smooth ramps; short pauses never
  move the music (short swells are jarring). Details: `shared/style/AUDIO.md`.
- The narrator sometimes pauses so viewers can absorb (like Grant Sanderson),
  only where it really matters, not on a timer: about one per minute at most.

## Media files (owner, 2026-12-17)

- Media files stay out of GitHub (no GitHub storage for images or audio).
  The owner keeps portraits in the work folder `Potraits/` at the repository
  root, one file per person ("Carl Friedrich Gauss.png"); music stays in
  `shared/music/`. Each folder's SOURCES.md records every file and where it
  came from. `.gitignore` keeps media out; `mathvid render` and `verify`
  stop with a clear message naming any missing file and where to put it.
- When a portrait or image would help, ask the owner for it.

## Saving work to GitHub (owner, 2026-12-17)

- Commit and push to the work branch `claude/project-thread-tloyn0` after
  every version or preview sent to the owner (code and text only; media
  stays untracked, see "Media files"). Never force-push; never push to main
  without asking.

## Sending a version (owner, 2026-12-17)

- One preview per chapter, in its own folder (owner, 2026-12-17):
  `~/Videos/Riemann previews/chapter N/vK.mp4`, chapter 0 = the intro. Each
  chapter counts its own versions from v1; a chapter that did not change gets
  no new version. `python -m mathvid chapters videos/<slug>` does all of it
  and opens the folder. Never overwrite or delete an older version.
- Give the owner the full path and `file://` link of each new version in the
  report. The owner can't find files in the build folder.

## Quality of my own review (owner, 2026-12-17)

- "Review like your job depends on it." Not only find what is wrong:
  actively look for what could be better, and improve it before sending.
- Run the checklist in `shared/style/QA.md` ("Review checklist") on every
  version, and report at least one concrete improvement per scene that goes
  beyond fixing bugs.

## Workflow (in this order)

1. Research  2. Script  3. Storyboard  4. Narration  5. Alignment
6. Animation  7. QA  8. Assembly  9. Publishing

- Get the owner's sign-off on the script and on the storyboard before moving
  on. Approving infrastructure is not approving content.

## Layout and typography (owner feedback, 2026-12-17)

- One font everywhere: Latin Modern Roman, the LaTeX formula font the owner
  liked ("6 = 2 x 3"). Shipped in `shared/fonts/`, set in `theme.FONT`.
- Structured, not scattered: every composition is centered, or a deliberate
  symmetric two-column layout. One headline slot at the top center
  (`theme.TITLE_Y`). Counters and readouts live in that slot too, never in a
  random corner. Nothing in the subtitle band.
- Labels attach to the thing they name (a curve's name next to the curve).
- Nothing overlaps anything else, ever (insets go into empty space). Checked
  automatically after every animation (`mathvid/overlap.py`); QA fails on any
  overlap of text, formulas, numbers or arrows (owner, 2026-12-18).
- All mathematics is LaTeX (MathTex/Tex): every formula, every ζ(s), π²/6,
  numbers in readouts, tables and axis labels. Plain words stay Text.
- No bright colour maps. For complex functions use a calm 3Blue1Brown-style
  grid transformation: thin lines in a muted palette, input plane on the
  left, output plane on the right (owner, 2026-12-18).
- Numbers that count up stay centered while they change.
- Motion is smooth and continuous: a walker never stops and starts at each
  number; a zoom does not stop halfway and restart.
- Before sending any output: review sampled frames at full size, check
  alignment, centering, overlaps and consistency, look for anything that can
  be improved, improve it, and only then reply.

## Chapter title cards (2026-12-17)

- Every chapter after the cold open starts with a short title card:
  "Chapter N" small, a thin gold rule that draws out, the chapter name large.
  No narration and no subtitles over it; it is the chapter's musical breath.
- Built once for every video (`mathvid/chapter_title.py`); spec in
  `shared/style/VISUAL_STYLE.md`. Turn off per video with `[titles] enabled = false`.

## Calm motion (owner, 2026-12-18)

- No zoom-in/zoom-out "pop" emphasis anywhere: no growing, shrinking,
  wiggling or bouncing to point at something. Emphasis is a soft colour glow,
  an underline or a box drawing in; nothing leaves its place. Scenes import
  `Indicate` from `mathvid.emphasis` (colour only); QA fails on any pop.
- Nothing snaps: brightness changes fade, equations glide, markers move in one
  continuous, monotone motion. QA fails on a big change in a single frame.
- When the story jumps to an idea (smooth waves make a step), give a short
  intuition first: no deep mathematics, just why we are doing it.
- Recap thumbnails are centred in their boxes with equal padding, captions
  readable (two rows of four rather than one long row).
- Outro: the round channel logo on the left (YouTube's subscribe element),
  two end-screen video slots on the right, sized like YouTube's elements.
  Logo file in `Logo/` (not in git).

## Headings and layout (owner, 2026-12-18, second round)

- Every heading is in title case: headlines, chapter cards, recap captions,
  the outro (Chicago style: small words such as a, of, the, and, from stay
  lowercase unless first or last). `headline()` applies it; a test checks
  every heading in the code. Body labels stay in sentence case.
- Side-by-side pictures (input/output): the arrow centred between them, every
  curve inside its panel, the output picture itself balanced left/right (pick a
  symmetric input grid) at a close zoom, never zoomed out to fit.
- No grow-in or shrink-in fades either: things fade in where they belong.
- When something is added to a curve (a wave to a line), show it travelling
  there and merging, never just fading out.
- Anything dimmed for staging is lit to full brightness when the narration
  gets to it (QA: "Text that never lit up").

## Between chapters (owner, 2026-12-18)

- Each chapter ends on a natural question or idea that makes the next chapter
  necessary. Never announce the next chapter; let the story ask for it.
- A real pause around every title card: about 1.4 s after the last word,
  the card, then about 1 s before the next chapter's first word (about 6 s
  word to word).

## Pronunciation (owner, 2026-12-18)

- Names of people are said the way they are said in their language
  (Lebesgue, Riemann, Hadamard, de la Vallée Poussin, Alpöge, ...).
  Dirichlet: the soft French-style "dee-ree-SHLAY", never the hard "KLAY".
- Words that run together get a short voice-only breath ([breaths] in
  pronunciation.toml, e.g. "and, of"); subtitles keep the written text. Add every
  new name to `shared/style/pronunciation.toml`.

## Working with the owner

- Keep token use reasonable: no needless re-reads, no huge outputs.
- Ask before pushing to `main`; work on a branch and open a PR.
- Working style (from 2026-12-18): when asked to "make all of the chapters",
  build every remaining chapter in one go without stopping for review between
  them; the owner reviews them all together afterwards. Still self-review every
  frame, write per-chapter previews (each new chapter starts at v1) and a
  full-video preview (`~/Videos/Riemann previews/full/vN.mp4`), push code and
  text, and send one report with every file:// link.

## Round of 2026-12-19
- Use the real mathematical term once the idea is explained ("analytic
  continuation"), not only a vague description.
- A picture that carries on into the next one morphs (Transform), never
  crossfades.
- A quiet note in small print may explain what is drawn (e.g. ln p step
  heights) without changing the narration.
- No text may run off the screen; QA fails it.
- Music: per-track loudness fixes and cut points go in video.toml
  ([music.gain], [music.clip]).
- Formulas: show only the elegant shape on screen; skipped steps and exact
  forms go in small print bottom-left. Instead of "(skipped)", invite viewers
  to ask for a Part 2 in the comments.
- Channel: "Quiet Infinity". Logo in Logo/ (kept out of git), masked to a
  circle in the outro.

## Planned: ElevenLabs narration (after the video is final)
- The owner will connect ElevenLabs and wants the final video revoiced with a
  warm, "godly" narrator voice (a separate thread picks the voice).
- The TTS layer gets an ElevenLabs backend that keeps the pause rules
  (mathvid/pauses.py), the pronunciation dictionary
  (shared/style/pronunciation.toml, via ElevenLabs pronunciation
  dictionaries or phoneme tags) and feeds its word timestamps into the same
  alignment and subtitles. Not built yet.
