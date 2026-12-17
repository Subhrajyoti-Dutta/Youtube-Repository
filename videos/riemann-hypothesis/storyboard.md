# Storyboard: The Riemann Hypothesis

Draft 1. One block per scene, in narration order. Cues (`[[name]]`) will be
placed in `narration.md` before the word named in the "Beats" line.

## Recurring objects (identical in every scene they appear in)

| Object | Look | Anchor factory |
|---|---|---|
| Number line | thin MUTED line, integer ticks, labels below | `number_line(x_max)` |
| Prime dots | PRIME yellow disks on the line; composites small COMPOSITE grey | `prime_dots(x_max)` |
| Staircase pi(x) | PRIME yellow step curve | `staircase(x_max)` |
| Gauss's curve li(x) | CURVE blue smooth curve | `gauss_curve(x_max)` |
| Error trace | HIGHLIGHT orange wiggle, with a zero line | `error_plot()` |
| sqrt boundary | two dashed MUTED curves +-sqrt(x)log(x)/(8 pi) | `rh_band()` |
| Coin walker | white token on a horizontal track | `coin_track()` |
| Zeta dial | a knob labelled s with a sum readout | `zeta_dial()` |
| Complex map | dark plane, faint GRID, colored domain picture | `zeta_map(region)` |
| Critical strip | band 0..1, center line CRITICAL_LINE purple | `critical_strip()` |
| Zeros | ZERO red dots on the purple line | `zero_dots(n)` |
| psi staircase + waves | PRIME steps, CURVE_2 green approximation | `wave_plot(k)` |

Rule: a recurring object never pops in or out at a cut. It morphs, moves, or
fades with controlled opacity inside a registered motion window.

## Chapter 0: The question worth a million dollars

### intro_primes
- **Main idea:** primes are the atoms of numbers and look unpredictable.
- **Beats:** black screen, number line fades in. `two`, `three`, `five`, `seven`, `eleven`, `thirteen`: each number lights up yellow exactly on its word. "molecules": 12 = 2x2x3 shown as yellow atoms clicking together (illustration). "where is the next one": a "?" hovers over the line past 13, line scrolls right, primes appear at irregular spacing.
- **Ends on:** number line 0..40 with prime dots (anchor `prime_dots(40)`).
- **Transition:** the line stays; everything else fades.

### intro_stakes
- **Main idea:** a 160-year-old open question with a $1M prize.
- **Beats:** line dims to 30% opacity and slides down. `1859` date card. An 8-page paper silhouette; one sentence glows (we show the German words "sehr wahrscheinlich" with translation "very likely"). `prize` "$1,000,000" counts up softly. "most important open problem": the paper shrinks to a small icon top-left.
- **Ends on:** dimmed `prime_dots(40)` at bottom.
- **Transition:** crossfade of the paper; the line is the continuing object.

### intro_promise
- **Main idea:** RH is about how evenly primes are spread; we'll see "music".
- **Beats:** prime dots brighten; a soft sine wave passes through them ("music"), then fades (illustration). `counting` a counter "0" appears top-left.
- **Ends on:** `prime_dots(40)` + counter at 0 (anchor `count_start`).

## Chapter 1: Counting primes

### ch1_staircase
- **Main idea:** counting primes as we walk draws a staircase.
- **Beats:** a walker moves along the line; at `two` the counter ticks to 1 and the first step rises out of the dot (morph: dot -> step). Same at `three`, `five`, `seven`; at `four` the walker passes and the line stays flat (flat segment glows grey). The staircase grows above the line as the walker continues to 40. Label "pi(x) = number of primes up to x" fades in, then fades to just "pi(x)".
- **Ends on:** `staircase(40)` over `number_line(40)`.

### ch1_irregular
- **Main idea:** up close the steps are irregular.
- **Beats:** camera zooms to 10..14: `eleven`, `thirteen` steps glow as a pair. Camera glides to 880..910 (line relabels smoothly, no duplicate geometry): `gap` the 19 empty numbers from 888 to 906 tick by in grey. `forever` question card "Do primes run out?" (pause for prediction, ~2 s).
- **Ends on:** wide view `staircase(1000)` (anchor).

### ch1_infinite
- **Main idea:** primes never run out (theorem).
- **Beats:** a list card "2, 3, 5" ; `multiply` they merge into "30"; `add` "+1 = 31"; remainders "31 ÷ 2 leaves 1, ÷3 leaves 1, ÷5 leaves 1" appear one by one. "missing from the list": 31 glows yellow and joins the list. Badge: THEOREM (Euclid). Card fades; staircase returns.
- **Ends on:** `staircase(1000)`.

### ch1_zoom_out
- **Main idea:** zoomed out, the staircase looks smooth.
- **Beats:** counter readouts at `hundred` 25, `thousand` 168, `million` 78,498 as the x-axis rescales continuously (stroke widths rescaled, the step curve is regenerated at each scale from data, cross-dissolved in small increments). By 10^6 the staircase looks like a smooth curve; it bends (subtle tangent arrows show the slope decreasing).
- **Ends on:** `staircase(10^6)` (anchor `big_staircase`).

### ch1_question
- **Main idea:** two questions: what is the curve, how far does the staircase stray?
- **Beats:** `curve` a faint dashed "?" curve over the staircase; `stray` a vertical double arrow between them. Label "The Riemann hypothesis" lands on the arrow.
- **Ends on:** `big_staircase` + arrow.

## Chapter 2: Gauss's guess

### ch2_gauss
- **Main idea:** Gauss counted primes in blocks of 1000.
- **Beats:** staircase slides right and dims; a stylized hand-written table (columns of thousands with prime counts: 168, 135, 127, 120, ... real values from data) scrolls on the left.
- **Ends on:** table + dimmed staircase.

### ch2_thinning
- **Main idea:** primes thin out: 1 in 7, 14, 21.
- **Beats:** three "windows" (strips of 1000 numbers near 10^3, 10^6, 10^9, real primes as dots) appear at `seven`, `fourteen`, `twentyone`; each shows "about 1 in 7/14/21". "add seven" arrows between them. `trillion` a fourth window with "?" (prediction pause).
- **Ends on:** four windows.

### ch2_digits
- **Main idea:** the chance of being prime depends on the number of digits: 1/log x.
- **Beats:** `twentyeight` the "?" becomes "1 in 28". Each window's label morphs into its digit count (4, 7, 10, 13 digits). `logarithm` word "logarithm ≈ how many digits" (the one new word of this chapter). Formula "chance ≈ 1 / log x" written only now.
- **Ends on:** formula card (anchor `density_formula`).

### ch2_density
- **Main idea:** the guess matches data.
- **Beats:** axes: x on log scale; `actual` yellow dots of measured fraction (data/primes.json density); `gauss` blue curve 1/ln x drawn through them.
- **Ends on:** density plot (anchor `density_plot`).

### ch2_area
- **Main idea:** add up the chances = area = Gauss's curve.
- **Beats:** thin vertical strips fill the area under 1/ln x from left to right (Riemann-sum style, continuous fill). A running total number climbs. `area` the area morphs (it is the running total) into the blue curve li(x) on new axes (explicit mapping: area total at x -> height of curve at x).
- **Ends on:** `gauss_curve(10^6)` alone.

### ch2_compare
- **Main idea:** Gauss's curve hugs the staircase.
- **Beats:** `big_staircase` fades in under the blue curve (same axes as ch1_zoom_out). Readouts at `million`: 78,498 vs 78,628, "off by 130". Axes rescale to 10^8: "off by about 750 out of 5.76 million".
- **Ends on:** both curves on 10^8 axes (anchor `both_curves`).

### ch2_pnt
- **Main idea:** proved in 1896 (prime number theorem).
- **Beats:** "percentage error" readout shrinking 0.17% -> 0.013% as axes grow. `theorem` badge THEOREM 1896 with names. `riemann` the small Riemann paper icon from intro_stakes slides back in beside the badge (callback).
- **Ends on:** `both_curves`.

## Chapter 3: How wrong is the guess?

### ch3_error
- **Main idea:** look at the leftover = staircase minus curve.
- **Beats:** continuous transformation: the blue curve flattens to the x-axis and the staircase is carried along (subtract the curve point by point), leaving the orange error trace. (The morph is literal: same x values, height = difference.)
- **Ends on:** `error_plot()` x up to 10^8 on log x axis.

### ch3_wiggles
- **Main idea:** the error wiggles and grows; how fast?
- **Beats:** the trace draws left to right; the envelope grows. `fast` a question mark at the right edge. "nothing to do with primes": the plot shrinks to the top-right corner (kept, not removed).
- **Ends on:** small error plot top-right.

### ch3_coins
- **Main idea:** random coin flips drift like a square root.
- **Beats:** `flip` a coin flips; walker steps right/left on `coin_track()`. Fast-forward: 100 walkers at once (seeded, deterministic) spread out; at `hundred` a bracket shows typical spread ~10; `tenthousand` ~100; `million` ~1000 (axis rescales). The spread envelope is drawn: sqrt(n) curve. Label "square root" (ILLUSTRATION badge is not needed: this is a real theorem about coins).
- **Ends on:** sqrt envelope plot.

### ch3_sqrt
- **Main idea:** RH = error grows like sqrt(x) log x.
- **Beats:** the small error plot returns to center; the coin sqrt envelope morphs into the dashed band around it (honest morph: shape similar, label changes to "sqrt(x) × log x"). Badge: "Equivalent to the Riemann hypothesis".
- **Ends on:** error plot + `rh_band()` (anchor `error_band`).

### ch3_meaning
- **Main idea:** primes are determined but as evenly spread as randomness.
- **Beats:** split screen: left the coin cloud, right the prime dots; captions "random" / "not random". `conspiracy` a hypothetical lumpy distribution of dots appears (labelled "what RH rules out", illustration) then dissolves.
- **Ends on:** `error_band`.

### ch3_check
- **Main idea:** data so far fits, but evidence isn't proof.
- **Beats:** the error trace redraws inside the band up to 10^8 (real data). Badge NUMERICAL EVIDENCE. `fooled` a brief warning icon (paid off in ch7). `euler` the plot dims; a portrait-free name card "Leonhard Euler, 1700s" fades in.
- **Ends on:** name card, dim plot fading out.

## Chapter 4: Euler's bridge

### ch4_sums
- **Main idea:** 1 + 1/2 + 1/3 + ... grows forever.
- **Beats:** bars of width 1 and heights 1, 1/2, 1/3 stack end to end along a ruler; running total readout grows slowly but without end. `forever` the ruler extends off-screen.
- **Ends on:** harmonic bars (fade out).

### ch4_squares
- **Main idea:** squares make it settle at pi^2/6.
- **Beats:** each bar morphs to its squared version (1, 1/4, 1/9...). Running total converges toward a dashed target line at 1.6449. `euler` target labels "?" then `pi` morphs to "π²/6". A faint circle traces around the pi (playful). Badge THEOREM 1734.
- **Ends on:** squares bars + total 1.645.

### ch4_dial
- **Main idea:** make the power a dial s; the sum is the zeta function.
- **Beats:** the exponent "2" lifts off and becomes the knob of `zeta_dial()` (semantic morph). Turning to `three`: bars shrink, total 1.202. Turning to `one`: total runs away (red). Turning above one: settles. `zeta` name "zeta(s)" appears under the dial.
- **Ends on:** `zeta_dial()` at s=2, total 1.645 (anchor `dial_at_2`).

### ch4_product
- **Main idea:** the same number from primes only.
- **Beats:** from `dial_at_2`, prime dots (2, 3, 5, 7 from the recurring line) fly in; each becomes a factor 1/(1 - 1/p²). Running product bar climbs 1.333, 1.5, 1.5625, ... toward the same dashed target (real data from zeros.json). `same` both totals glow together.
- **Ends on:** sum (top) and product (bottom) both at the target.

### ch4_why
- **Main idea:** unique factorization makes sum = product.
- **Beats:** the factor for 2 unfolds into 1 + 1/4 + 1/16 + ...; same for 3. A grid of pairwise products fills with terms 1/(2^a 3^b)², each tile labelled with its number (6, 12, 18 ...). Tiles slide into the sum row and land exactly on their slots; every slot filled once (illustrated for small numbers).
- **Ends on:** sum row = product row.

### ch4_bridge
- **Main idea:** zeta links whole numbers and primes.
- **Beats:** left bank "1, 2, 3, 4, ..." (regular), right bank prime dots (wild), a bridge labelled zeta(s) between. `line` the dial s glides on a horizontal number line under the bridge; `new` the line tilts out of the page into a plane (transition to ch5).
- **Ends on:** a plane seen at an angle with the dial point on it (anchor `plane_intro`).

## Chapter 5: Riemann's map

### ch5_plane
- **Main idea:** numbers can live on a flat map.
- **Beats:** the plane settles flat; horizontal axis = usual numbers (ticks -2..3), a vertical axis appears. A point moves right/left/up/down. Two points add (arrow tip-to-tail, shown once). No i, no formulas. Word "complex numbers" appears once.
- **Ends on:** empty `zeta_map` axes (anchor `map_axes`).

### ch5_colors
- **Main idea:** color each input by where its output lands.
- **Beats:** a small color wheel legend in the corner. `feed` one input point and its output point on a mini-map; the input tile takes the output's color. Then the coloring sweeps across the right half of the map (real colored domain picture computed from mpmath zeta, cached as an image in data/).
- **Ends on:** right half colored (Re s > 1.2).

### ch5_wall
- **Main idea:** Euler's sum stops working at the line through 1.
- **Beats:** the coloring tries to extend left and frays (noise) at the vertical line through 1, which glows; label "the sum breaks down here". `runs_out` left half stays dark.
- **Ends on:** half map + glowing wall.

### ch5_continue
- **Main idea:** there's only one smooth way to continue (theorem; the picture is a cartoon).
- **Beats:** an arc of a circle; the rest of the circle completes in dashed then solid (analogy). Badge CARTOON. Back to the map: the coloring flows smoothly left across the wall and covers the whole map (real continuation picture). `pole` a bright point at s = 1 marked "the one exception". Badge THEOREM.
- **Ends on:** full colored map (anchor `full_map`).

### ch5_zeros
- **Main idea:** zeros are where all colors meet; trivial ones at -2, -4, ...
- **Beats:** zoom to a point where colors swirl around: label "zero". `trivial` red dots at -2, -4, -6 pop gently (scale from 0 with fade) on their words. Caption "trivial zeros: well understood".
- **Ends on:** `full_map` + trivial zeros.

### ch5_strip
- **Main idea:** the interesting zeros sit on the line through 1/2.
- **Beats:** the band 0..1 lights up (`critical_strip()`); the rest of the map dims. Camera rises along the strip: `first` dot at 14.13 (label), `second` 21.02, `third` 25.01; more dots appear as we climb (first 100 from data).
- **Ends on:** strip with zeros up to height ~60 (anchor `strip_zeros`).

### ch5_statement
- **Main idea:** RH: all interesting zeros on the line.
- **Beats:** the center line pulses; text "All interesting zeros lie on this line" + badge CONJECTURE. A hypothetical zero off the line is shown as a hollow ghost dot with a red cross ("not ruled out yet"). `primes` the staircase reappears faintly beside the strip.
- **Ends on:** `strip_zeros` left, faint staircase right.

## Chapter 6: The music of the primes

### ch6_formula
- **Main idea:** zeros build the prime staircase.
- **Beats:** the faint staircase slides to center and becomes the psi staircase (morph; steps change height; extra small steps at `four`, `eight`, `nine` highlighted). The strip shrinks to a narrow column at the left edge (kept as the "keyboard").
- **Ends on:** `wave_plot(0)` with psi staircase, strip at left (anchor `wave_stage`).

### ch6_start
- **Main idea:** start from the smooth average.
- **Beats:** `smooth` green line drawn (approx k=0 from data/waves.json).
- **Ends on:** `wave_plot(0)`.

### ch6_first_wave
- **Main idea:** each zero adds a wave.
- **Beats:** the first zero in the strip pulses; a green wave leaves it and travels to the plot (shown alone below the main plot, single_waves[1]); `add` it merges into the green line, which morphs to approx k=1.
- **Ends on:** `wave_plot(1)`.

### ch6_more_waves
- **Main idea:** more zeros, sharper steps.
- **Beats:** `second` k=2, `third` k=3, `fifth` k=5, `ten` k=10, `twenty` k=20, `hundred` k=100 (continuous morph between data curves; each zero in the strip pulses as its wave joins).
- **Ends on:** `wave_plot(100)` (anchor `waves_100`).

### ch6_music
- **Main idea:** zeros are notes; primes are the chord.
- **Beats:** the strip becomes piano-key-like (zeros = keys); each pulse plays a tiny visual ripple. Labels "height = pitch", `loud` "distance from center line = loudness".
- **Ends on:** `waves_100` + labels.

### ch6_loudness
- **Main idea:** on the line, waves grow like sqrt(x); off it, faster.
- **Beats:** one wave over a long range; its envelope traced: matches the dashed sqrt band from ch3 (same object returns, recolored lightly). `rogue` a ghost zero at 0.7 placed in the strip (labelled HYPOTHETICAL); its wave grows like x^0.7 and bursts out of the band, swamping the others.
- **Ends on:** band + calm waves, rogue faded out.

### ch6_equivalence
- **Main idea:** the two forms of RH are the same statement.
- **Beats:** split: left strip with zeros on the line, right error trace inside the band. Riemann's formula drawn as a bridge between them (callback to ch4 bridge shape). `map` and `counting` labels light alternately.
- **Ends on:** split picture (anchor `two_sides`).

## Chapter 7: The complete picture

### ch7_evidence
- **Main idea:** what is known.
- **Beats:** three cards stack: `hardy` "infinitely many on the line, 1914, THEOREM", `fortyone` "more than 41%, THEOREM", `trillion` "every zero up to height 3 trillion, CHECKED BY COMPUTER". Strip zoom-out animation: the shown zeros shrink into a dense purple line climbing off screen.
- **Ends on:** three cards.

### ch7_not_proof
- **Main idea:** checks are not proof; Littlewood.
- **Beats:** the "fooled" warning icon from ch3 returns; plot of li(x) - pi(x) staying positive in all checked data; `littlewood` an arrow far to the right "crosses zero somewhere far beyond": illustration, not to scale (badge). Badge CONJECTURE returns on RH.
- **Ends on:** CONJECTURE badge.

### ch7_why_care
- **Main idea:** many theorems are waiting on RH.
- **Beats:** a wall of small cards "assume the Riemann hypothesis..." (generic, unlabelled); `true` they flip to green all at once (illustration).
- **Ends on:** wall dims.

### ch7_recap
- **Main idea:** the whole story in one continuous pan.
- **Beats:** the camera pans over the anchors from each chapter laid side by side (rebuilt fresh from factories): prime dots -> staircase + Gauss's curve -> error in band -> Euler bridge -> full map -> strip zeros -> waves_100 -> band. Each lights up on its narration word.
- **Ends on:** waves rebuilding the staircase.

### ch7_close
- **Main idea:** one sentence, unsolved; invitation.
- **Beats:** the 1859 paper icon returns; its glowing sentence; fade to the number line with prime dots (matching the very first frame: bookend). Cross-fade into the shared outro.
