# Lessons learned (read before every task)

Things that went wrong before, why, and the rule that prevents a repeat.
Newest first. Never delete an entry; mark it "superseded" if it stops applying.

## 2026-12-17: First animation preview was too static

**What happened.** The intro and chapter 1 preview had long stretches where
little moved, the staircase build-up looked weak, and axis numbers were too
big. Automated QA passed because it only checked sync and continuity.

**Rules.** QA now also measures motion: any stretch longer than 2.5 s with no
visible change fails. Before sending a preview, look at frames sampled every
few seconds across the whole thing, not only at transitions.

## 2026-12-17: The previous attempt (made with ChatGPT) was too mathematical

**What happened.** The video output looked good, but the content became too
complicated too fast. Even the owner, a master's student in statistics, had to
work through deep mathematics to follow it, so it stopped being interesting.
It felt like a math lecture, not pop science.

**Why it failed.**
- Ideas were introduced faster than the viewer could absorb them.
- Formulas and technical machinery came before the viewer had a reason or a
  picture.
- Looking good was treated as enough; following along was not checked.

**Rules that follow.**
1. Each chapter has one main idea, stated in one plain sentence in the
   storyboard. If a chapter needs two sentences, split or cut it.
2. "Difficulty budget": the script review checks every chapter against the
   question "could a curious 16-year-old follow this?" Anything that fails is
   rewritten as a picture or removed.
3. No derivations on screen. Show the result as a picture; mention that a
   proof exists if it matters.
4. Jargon budget: introduce at most one new technical word per chapter, and
   only after the thing it names has been shown.
5. Complex analysis, analytic continuation, and similar machinery are only
   ever shown as pictures and analogies, never as computations.
6. Before narration, read the script aloud in your head as a viewer and mark
   every place where you would have to pause to think. Fix each one.

## 2026-12-17: Edge TTS pause problems and the failed fix

**What happened.** Edge TTS sometimes pauses in the wrong place ("2, 3 ... and
5" instead of "2, ... 3, and 5"). The owner had to watch the whole video to
find these. ChatGPT tried transcribing the audio with word timestamps; with
10,000+ words it missed the real problems and invented ones that were not
there.

**Rule.** Do not use speech recognition to find pauses. Use the timings that
Edge TTS itself reports for each word (exact, no guessing), confirm every
suspected gap against the waveform's actual silence, and compare it with what
the punctuation says the pause should be. Repair automatically and produce a
short review file containing only the repaired spots. See
`mathvid/pauses.py`.
