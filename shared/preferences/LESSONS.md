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

## Axis numbers stayed big after "fixing" them (2026-12-17)

- What happened: `theme.AXIS_LABEL_SIZE` was set, but Manim's
  `NumberLine.add_labels` overwrites each label's `font_size` with the axis's
  own default (36) unless `font_size=` is passed to `add_labels` itself.
  Only looking at extracted frames revealed it.
- Rule: always pass `font_size=` to `add_labels`, and check every visual
  change on decoded frames, never on the code alone.
- Also: QA's stillness check missed nothing but flagged slow fades as still;
  it now also compares each frame with the one a quarter second earlier.

## Scattered layout and mixed fonts (2026-12-17)

- What happened: the second preview put things wherever there was space (a
  year top-left, a stamp far right, a counter in a corner), mixed the system
  sans/serif with the LaTeX font, used paraphrased captions instead of
  subtitles, stopped the walker at each number, and zoomed out in two jerky
  steps. The owner called it disorganized.
- Root cause: no layout system, and the self-check looked for bugs, not for
  presentation quality.
- Rules: the layout grid in VISUAL_STYLE.md; one font; subtitles from the
  narration; continuous motion paths (`monotone_path`, `knot_rate`); and a
  full-size frame review for alignment and polish before every reply.

## Ticks that did not match their numbers (2026-12-17)

- What happened: in a window from 884 to 910 the tick marks sat at 884, 889,
  894 ... while the numbers sat at 885, 890, 895. The owner found it, not me.
- Root cause: Manim puts ticks at x_min + k*step, our labels at multiples of
  the step; and my review looked for bugs I already knew about instead of
  checking every element of every frame.
- Rules: ticks and numbers come from one list (`mathvid/components.py`,
  tested in `tests/test_axes.py`); the review checklist in
  `shared/style/QA.md`; review like the job depends on it, and improve, not
  only fix.

## The coin cloud showed the wrong spread (2026-12-17)

What happened: at "10,000 flips" and "1,000,000 flips" the green dots sat in
a band far narrower than the dashed "about 100 / 1,000 steps" marks. Once a
stage had settled, the scene drew the walkers' 100-flip positions on the
wider line. The subtitles also ran ahead: "After a million flips" was heard
while the screen still said 10,000. My review looked at the layout of those
frames, not at whether the picture said what the narration said.

Rules:
- For every frame with a number or a claim, check the picture against the
  narration and the maths ("do 2/3 of the dots sit inside the marks?").
- Data-driven pictures get an automated check of what is actually drawn,
  converted back to data units (tests/test_coins.py does this for the cloud).
- A visual change lands at the start of the sentence that announces it; put
  the cue on the first word, not on a word in the middle.
- If the narration says something changes ("the curve starts to bend"), the
  change must be big enough to see at the chosen scale. Zoom the plot until it
  is (chapter 6: 0..40 hid the first wave; 0..24 shows it).
- Never Indicate a group of separate dots or ticks with a scale factor: it
  scales the group about its centre and throws the members apart. Indicate
  each member in place (`each()` in the chapter 5-7 scenes).
- Manim z-order: FadeIn/Create put a mobject on top. Add covers and labels in
  the order they must stack, and `bring_to_front` the covers after a fade.
  FadeIn of a mobject whose opacity was set to 0 stays invisible.
- A "breathing" pulse must change pixels: same colour at scale 1.0 is a still
  frame to the viewer and to QA. Use a small scale (1.06) or another colour.

## A sentence in a different accent (2026-12-18)

What happened: the Multilingual voice decided "No hidden conspiracy, no secret
bias, no surprising clumps" was not English and read it with a thick accent.
Nothing in our checks listened to the voice.

Rules:
- English-only voice (`en-US-AndrewNeural`).
- Narration writes a voice report; QA fails when pitch, range, speed or voice
  colour jump together in one sentence.

## Overlaps the owner found before I did (2026-12-18)

What happened: "21.300" sat on top of the "never stops" label, a circle was
not centred on π²/6, ζ(s) was plain text, primes vanished mid-product, and
the chapter 5 colour patches flickered. My frame review missed them.

Rules:
- An automatic overlap check runs after every animation of every scene and
  fails QA; it is not a substitute for looking, but it catches what tired eyes
  miss.
- Things the narration still talks about stay on screen.
- Prefer calm line drawings over colour maps; a picture that changes every
  frame (patches swapping places) reads as flicker.

## A fact that drifted (2026-12-18)

What happened: chapter 7 credited the 41% result to the wrong source. Every
named result now carries its authors and year on screen, checked against
research/claims.md.

## Zoom pops and snaps (2026-12-18)

What happened: almost every emphasis was manim's Indicate, which scales the
object up and down; the owner found it jumpy and hated it. Several things also
snapped: primes brightened in one frame, an equation jumped to the centre at a
scene cut, the product marker sped up and leapt, and every animation stopped
one frame short of its end state so the next frame jumped.

Rules:
- `mathvid.emphasis.Indicate` only changes colour; QA fails on any pop.
- SyncedScene.play stretches every rate function so the last frame shows the
  end state; QA has a snap detector (a big change in one isolated frame).
- Things that will be on screen in the next scene move there inside this
  scene (checked by the boundary diff).
- Do not morph one picture into a very different one (the strip squashed into
  a key column looked broken): fade the old one out, then the new one in.
- Hidden snaps the detector found: a copy laid exactly on its original doubles
  the brightness in one frame (start travelling copies invisible); a window's
  height that follows pi(x) jumps at every prime (use a joined-up pi); a ripple
  ring added at full size pops in; Create of a number-line group drew the whole
  line at once (fade it in).
- A colour glow must change brightness, not only hue, or the picture reads
  as frozen (yellow to orange is invisible on a phone).

## Two animations on one object (2026-12-18)

`self.play(x.animate.set_opacity(1), Indicate(x))` leaves x dim: both start
from the same state and the last one wins. Light it first, glow after. QA now
lists any text that is on screen for a while and never reaches full brightness.
The render cache must hash every library file scenes use (emphasis.py was
missing, so unchanged scenes kept the old look).
