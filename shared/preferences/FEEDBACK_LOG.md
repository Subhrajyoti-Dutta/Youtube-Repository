# Feedback log

Every piece of feedback from the owner, dated, with what changed in response.
Append only.

| Date | Feedback | Change made |
|------|----------|-------------|
| 2026-12-17 | Initial brief: 3B1B-style pop-science channel, first video on the Riemann hypothesis (~30 min). Previous ChatGPT attempt was too mathematical. | Created PREFERENCES.md, LESSONS.md, VISUAL_STYLE.md, QA.md, VOICE.md and the pipeline. |
| 2026-12-17 | Merged script draft 1 and storyboard draft 1 without changes. | None. |
| 2026-12-17 | Chose to extend the Riemann video from ~21 to ~28 minutes. | PREFERENCES: length guidance and words-per-minute for planning; additions drafted for sign-off. |
| 2026-12-17 | Preview of intro + chapter 1: not enough animation (stagnant stretches), want more on-screen text, staircase animation weak, axis numbers too big, show "Bernhard Riemann" (maybe an image); asked me to check frames myself. | PREFERENCES "Animation density" section; theme.AXIS_LABEL_SIZE; QA stagnation check; rework of intro and chapter 1. |
| 2026-12-17 | Supplied a Riemann portrait; asked to be asked for images whenever one would be better. | PREFERENCES: ask the owner for images; portrait used in the intro. |
| 2026-12-17 | Second preview: mixed fonts, captions not real subtitles and too big, scattered and uncentered layout (1859, stamp, prize), odd question-mark motion, triangle under the line, staircase not smooth, poor arrow, zoom stopping at 30,000, inset overlapping. Review and improve before sending. | PREFERENCES "Layout and typography"; VISUAL_STYLE "Layout"; LESSONS entry; theme font + layout grid; subtitles module; intro and chapter 1 rebuilt. |
| 2026-12-17 | Use version 3 (cloud rework) as the working version on the laptop; do not render in the cloud any more. | PREFERENCES "Rendering": render only on the owner's laptop; laptop's own rework kept on local branch laptop-version-backup. |
| 2026-12-17 | Use the five Cylinder tracks as background music in random order, duck under the narrator, 125 % when the narrator is silent, a curious track for the intro; narrator should sometimes pause so viewers can absorb; then move on to the next chapter. | mathvid/music.py + AUDIO.md; Cylinder One opens (analysis: brightest, plucky); 7 absorb pauses in chapters 0-2; PREFERENCES section. |
| 2026-12-17 | Portraits are in the work folder; don't upload them to GitHub, don't use GitHub storage unnecessarily. | Media untracked and gitignored; pipeline reads Potraits/ and checks for missing media; Hadamard and de la Vallée Poussin portraits used in ch2_pnt. |
| 2026-12-17 | Commit to GitHub periodically, maybe after each version. | Push the work branch after every version/preview; media never pushed. |
| 2026-12-17 | Always give me a link to the video after every version; I can't find it through the file explorer. | Previews copied to ~/Videos/Riemann previews as vN; folder opened; full path + file:// link in every report; `--version/--label` on mathvid preview. |
| 2026-12-17 | Music swells on every pause; on short pauses it is jarring. Only a gap of a certain length should trigger the increase. | Swell only in silences of 2.5 s or more (`swell_min_gap`), 0.4 s delay, 0.8 s cosine rise, falls 0.6 s before the next word. |
| 2026-12-17 | X ticks don't match the numbers. Review your own output like your job depends on it: not only fix, also improve. | Ticks drawn from the same list as the numbers (components.py + test); review checklist in QA.md, one improvement per scene. |
| 2026-12-17 | Previews mixed in one folder: one folder per chapter (chapter 0, 1, ...), each starting at v1. | `mathvid chapters`; ~/Videos/Riemann previews/chapter N/vK.mp4; old files moved to "old (before folders)". |
| 2026-12-17 | 8 parallel renders (16 cores), faster rendering, zero compression and maximum quality; drafts stay 480p30. | 8 jobs, longest first, incremental renders; lossless scene files; one encode: CRF 16 draft, CRF 12 final 4K60. |
| 2026-12-17 | Coin cloud spread wrong at 10,000 and 1,000,000 flips; screen behind the narration; "the error" inset messy. | Root cause fixed + test of the drawn spread; cues on the first word; inset redrawn thin and averaged. |
| 2026-12-17 | A heading scene before every chapter: "Chapter 3: [name]". | Shared title card for all videos (mathvid/chapter_title.py), silent, a music breath, seamless in and out. |
| 2026-12-18 | "make all of the chapters. i will review them all together" | Built chapters 5, 6, 7 and the outro in one go; per-chapter v1 previews plus a full-video preview; working style saved in PREFERENCES.md. |
| 2026-12-18 | One sentence read in a thick different accent; names should be pronounced properly (e.g. Lebesgue). | English-only voice; voice-jump check in narration and QA; pronunciation dictionary (respelled for TTS only, checked against native voices). |
| 2026-12-18 | Overlaps in ch4, π²/6 circle off-centre, ζ(s) not LaTeX, primes vanish, ch5 colour map flickers and is too bright; add the 2026 AI-proof news; functional equation and trivial zeros; chapter transitions with a reason and a real pause. | Overlap check after every animation + QA; all math in LaTeX; ch5 rebuilt as a grid input-to-output map; mirror formula with the sine factor; ch7 news section (approved wording); bridges at chapter ends; ~6 s word-to-word around each title card. |
