<!--
The Riemann Hypothesis: pop-science script, draft 1.
Target: about 28 minutes plus the shared outro (~4,000 words at ~145 words/min).
Animation cues ([[name]]) are added at the storyboard stage.
Status words the narrator must say are in the text: "proved", "nobody could
prove (for 167 years)", "checked by computer", "claimed, machine-checked, not yet understood".
-->

# chapter: The Question Worth a Million Dollars
## scene: intro_primes
[[here]]Here are the [[primes]]prime numbers. [[two]]Two, [[three]]three, [[five]]five, [[seven]]seven, [[eleven]]eleven, [[thirteen]]thirteen. Numbers that [[split]]can't be split into smaller whole numbers [[multiplied]]multiplied together. Every other whole number is [[built]]built out of them, the way [[molecules]]molecules are built out of atoms.

They [[simple]]look simple. And yet, if I ask you a very [[innocent]]innocent question, [[next]]where is the next one, [[nobody]]nobody on Earth can give you a neat rule. They seem to [[pop]]pop up wherever they like.

## scene: intro_stakes
In [[year]]1859, a German mathematician named [[riemann]]Bernhard Riemann wrote an [[paper]]eight page paper about counting primes. Buried in the middle of it was [[sentence]]a single sentence. He said a certain statement was [[likely]]"very likely" true, and that he had [[aside]]set it aside after a few quick attempts to prove it.

[[later]]For more than a hundred and sixty years, [[unproved]]nobody could prove it. [[pause 3.0]] It is called [[rh]]the Riemann hypothesis. There is a [[prize]]one million dollar prize for solving it, and many mathematicians consider it [[important]]the most important open problem in all of mathematics. [[until]]Until, maybe, now. Stay to the end, and I'll tell you [[news]]what happened in 2026.

## scene: intro_promise
Here is what I find [[wonderful]]wonderful about it. Underneath all the [[scary]]scary vocabulary, the Riemann hypothesis is a statement about [[evenly]]how evenly the primes are spread out. It says that the primes, [[wild]]as wild as they look, are hiding a kind of [[music]]music. And by the end of this video, you will be able to [[see]]see that music, and [[understand]]understand exactly what the hypothesis claims, without needing anything beyond [[school]]school math.

Let's [[start]]start the way mathematicians always start. By [[counting]]counting. [[pause 3.5]]

# chapter: Counting Primes
## scene: ch1_staircase
Let's [[walk]]walk along the number line and keep a [[running]]running count of how many primes we have passed. At [[one]]one, we've seen none. At [[two]]two, our count [[stepsup]]steps up to one. At [[three]]three, two. [[four]]Four is not prime, so the count [[flat]]stays flat. [[five]]Five, three primes. [[seven]]Seven, four.

If we [[draw]]draw this count as we walk, we get a [[staircase]]staircase. Every prime is [[stepup]]a step up. Mathematicians call this staircase [[pi]]pi of x, [[meaning]]the number of primes up to x. Don't [[worry]]worry about the name. Just [[picture]]picture the staircase.

## scene: ch1_irregular
[[upclose]]Up close, the staircase is [[mess]]a mess. Sometimes two steps come [[pair]]right after each other, like [[eleven]]eleven and thirteen. Sometimes there is [[stretch]]a long flat stretch with no primes at all. Between [[e887]]eight hundred and eighty seven and [[n907]]nine hundred and seven, there are [[nineteen]]nineteen numbers in a row with no prime. [[pause 1.0]]

Before we go on, [[question]]here's a question for you. If you [[further]]walk further and further out, do you think the primes [[forever]]keep coming forever? Or do they [[runout]]eventually run out? [[pause 1.2]]

## scene: ch1_infinite
They [[never]]never run out. This one is a [[theorem]]theorem, proved more than [[ago]]two thousand years ago, and the idea fits in [[breath]]one breath. Take any [[list]]list of primes, [[multiply]]multiply them all together, and [[add]]add one. That new number leaves a [[remainder]]remainder of one when you divide it by [[anyprime]]any prime on your list, so its prime [[blocks]]building blocks must be primes that were [[missing]]missing from the list. No list can [[complete]]ever be complete.

## scene: ch1_zoom_out
So the staircase [[climbs]]climbs forever. Now let's [[zoom]]zoom out. Up to [[hundred]]one hundred, there are twenty five primes. Up to a [[thousand]]thousand, one hundred and sixty eight. Up to a [[million]]million, seventy eight thousand, four hundred and ninety eight. [[pause 1.0]]

And as we zoom out, [[surprising]]something surprising happens. The messy staircase starts to [[smooth]]look smooth. Like a [[coastline]]coastline seen from an airplane, the jagged details [[blur]]blur into a gentle curve. It [[rising]]keeps rising, but it [[bends]]bends a little, rising a bit [[slowly]]more slowly as we go.

## scene: ch1_question
So now we have [[two]]two questions. What is that [[curve]]smooth curve? And how far does the real staircase [[stray]]stray from it? The [[first]]first question was answered more than a century ago. The [[second]]second question is [[rh]]the Riemann hypothesis. [[pause 3.5]]

# chapter: Gauss's Guess
## scene: ch2_gauss
Around the year 1792, a teenager named [[gauss]]Carl Friedrich Gauss was doing something that sounds [[boring]]incredibly boring. He was [[counting]]counting primes, in [[blocks]]blocks of a thousand numbers at a time, by hand, from tables. He [[pattern]]noticed a pattern.

## scene: ch2_thinning
Near one thousand, about one in [[seven]]seven numbers is prime. Near a million, about one in [[fourteen]]fourteen. Near a billion, about one in [[twentyone]]twenty one.

[[look]]Look at those numbers. [[s7]]Seven, [[s14]]fourteen, [[s21]]twenty one. Every time we [[multiply]]multiply our position by a thousand, [[add]]we add seven. Before I tell you what that means, [[guess]]can you guess what the gap will be near a [[trillion]]trillion? [[pause 1.5]]

## scene: ch2_digits
It's about one in [[twentyeight]]twenty eight. The primes are thinning out, but in a very [[gentle]]gentle and [[orderly]]orderly way. Every time a number gets [[digits]]three digits longer, primes become a [[rarer]]fixed amount rarer. The chance that a number is prime [[depends]]depends on how many digits it has.

[[function]]There is a function that does exactly this kind of thing: [[logarithm]]the logarithm. Roughly, it [[measures]]measures how many digits a number has. [[guessed]]Gauss guessed that near a number x, [[chance]]the chance of landing on a prime is about [[formula]]one over the logarithm of x.

## scene: ch2_density
Let's check his guess. Here is the [[actual]]actual fraction of primes [[near]]near each of these numbers, [[computer]]measured by computer. And here is [[gausscurve]]Gauss's one over logarithm. They [[match]]match remarkably well.

## scene: ch2_area
Now, if you know the chance of a prime at [[point]]every point, you can estimate [[howmany]]how many primes there are up to x. You [[addup]]add up all those little chances as you walk along. Picture the [[area]]area under this thinning curve. That area is [[estimate]]Gauss's estimate for the staircase. It has a name, [[name]]the logarithmic integral, but you can just think of it as [[gcurve]]Gauss's curve.

## scene: ch2_compare
Let's put Gauss's curve next to [[together]]the real staircase. Up to a [[million]]million, the staircase counts [[count1]]seventy eight thousand, four hundred and ninety eight primes. Gauss's curve [[predicts]]predicts about [[count2]]seventy eight thousand, six hundred and twenty eight. It's [[off]]off by about one hundred and thirty, [[outof]]out of nearly eighty thousand. [[pause 1.0]] Up to a [[hundredmillion]]hundred million, it's off by about seven hundred and fifty, [[outof2]]out of almost six million.

## scene: ch2_pnt
For a hundred years, this was only an [[observation]]observation. Then, in [[year]]1896, two mathematicians, [[hadamard]]Jacques Hadamard and [[poussin]]Charles de la Vallée Poussin, [[proved]]independently proved that Gauss was right. As you go [[further]]further out, the [[percent]]percentage error of Gauss's curve shrinks towards zero. This is a [[theorem]]theorem now, called the prime number theorem. [[pause 1.0]]

And here is a [[twist]]twist we'll come back to. [[both]]Both proofs relied on [[riemann]]the ideas from Riemann's paper. But right in percentage terms can still mean [[wrong]]wrong by a lot. So how wrong is the guess, really? [[pause 3.5]]

# chapter: How Wrong Is the Guess?
## scene: ch3_error
So Gauss's curve is right in [[percent]]percentage terms. But mathematicians want more. They want to know [[size]]the size of the mistake itself. Let's take [[take]]the real staircase, [[subtract]]subtract Gauss's curve, and look only at [[left]]what's left over. That leftover is [[error]]the error.

## scene: ch3_wiggles
[[here]]Here it is. It [[wiggles]]wiggles. It's not tiny, and it [[grows]]grows as we go further out. But [[fast]]how fast does it grow? That's the real question.

To get a feeling for what "small" should mean here, let me show you something that has [[nothing]]nothing to do with primes.

## scene: ch3_coins
[[flip]]Flip a coin. Heads, [[right]]take a step to the right. Tails, [[left]]a step to the left. After [[hundred]]a hundred flips, where do you expect to be? [[pause 1.0]]

Typically, you'll end up [[ten]]around ten steps from where you started. [[tenthousand]]After ten thousand flips, [[hundredsteps]]around a hundred steps away. [[million]]After a million flips, [[thousandsteps]]around a thousand.

Do you see [[pattern]]the pattern? The typical distance is [[sqrt]]the square root of the number of flips. Pure randomness, with no hidden bias, [[drifts]]drifts away from the middle like a square root. [[faster]]Not faster.

## scene: ch3_sqrt
Now here is [[remarkable]]a remarkable fact. The Riemann hypothesis, [[worth]]the statement worth a million dollars, can be stated like this: the error in Gauss's guess [[grows]]grows like a square root. More precisely, like [[precisely]]the square root of x, times a logarithm. It's not quite the same as the coin flips, but [[close]]it's close enough to keep in mind.

## scene: ch3_meaning
Think about what that means. The primes are [[notrandom]]not random. They are [[determined]]completely determined. Yet the Riemann hypothesis says that they [[stray]]stray from Gauss's prediction no more than [[coins]]random coin flips stray from the middle. No hidden [[conspiracy]]conspiracy, no secret bias, no surprising [[clumps]]clumps. The primes are [[evenly]]as evenly spread as they could possibly be.

## scene: ch3_check
Let's [[test]]test it. Here's [[theerror]]the error, and here is [[boundary]]the boundary the Riemann hypothesis predicts. Up to [[hundredmillion]]a hundred million, the error stays inside. That is [[evidence]]numerical evidence, not a proof. Numbers can [[fool]]fool you, and in number theory they famously have. So we need to understand [[why]]why this boundary should hold. To find out, we need to meet [[function]]Riemann's strange function. And to meet it, we need to start with a much older idea, from the mathematician [[euler]]Leonhard Euler. [[pause 3.5]]

# chapter: Euler's Bridge
## scene: ch4_sums
Let's add up some fractions. [[one]]One, plus [[half]]a half, plus [[third]]a third, plus [[quarter]]a quarter, and so on [[forever]]forever. Does this sum [[settle]]settle down to some number, or does it [[grow]]grow forever?

It [[grows]]grows forever. It grows [[slowly]]very slowly, but it [[never]]never stops. That fact was known in the [[middle]]Middle Ages.

## scene: ch4_squares
Now let's [[square]]square every denominator. [[one]]One, plus [[quarter]]one quarter, plus [[ninth]]one ninth, plus [[sixteenth]]one sixteenth. This time, the sum [[settles]]does settle down. It [[creeps]]creeps towards about [[value]]one point six four five.

For years, [[nobody]]nobody could tell what that number was. Then, in [[year]]1734, Euler found it. It's [[pi]]pi squared, divided by six. Yes, the [[circles]]same pi as in circles, appearing in a sum that has [[nocircles]]no circles in it at all. That's a [[theorem]]theorem, and it made Euler [[famous]]famous.

## scene: ch4_dial
Here's an idea. Let's turn the power into a [[dial]]dial, and call it [[s]]s. When s is [[two]]two, we square the denominators. When s is [[three]]three, we cube them. When s is [[one]]one, we're back to the sum that grows forever. For every setting of the dial [[above]]above one, the sum settles down to some number. This machine, which takes a setting s and [[gives]]gives back the sum, is [[zeta]]the zeta function.

## scene: ch4_product
Now comes the [[magic]]magic. Euler discovered that the zeta function has a [[second]]second, completely different description, one that [[primes]]only uses primes.

Take the first prime, [[two]]two, and build this little fraction from it. Do the same with [[three]]three, and with [[five]]five, and with [[seven]]seven, and [[multiply]]multiply all those fractions together. [[watch]]Watch the product. It [[climbs]]climbs, and climbs, towards the [[same]]very same number, pi squared over six.

## scene: ch4_why
[[why]]Why on earth would that happen? Here's the idea. Each of these prime fractions [[secretly]]secretly contains a whole sum of its own. When you [[multiply]]multiply them all out, every [[combination]]combination of primes appears exactly once, and every whole number is [[exactly]]exactly one such combination. That's just the fact that every number is [[built]]built out of primes in exactly one way. So the [[sum]]sum over all numbers, and the [[product]]product over all primes, are [[same]]the same thing.

## scene: ch4_bridge
This is [[bridge]]the bridge. On one side, [[whole]]all the whole numbers, which are perfectly [[regular]]regular and easy to understand. On the other side, [[primes]]the primes, which are [[wild]]wild. The zeta function stands [[middle]]in the middle, with one foot on each side. If we [[understand]]understand the zeta function well enough, we [[learn]]learn about the primes.

Euler only ever turned the dial to [[line]]ordinary numbers on a line. Riemann's big idea was to let the dial go [[new]]somewhere new. [[pause 3.5]]

# chapter: Riemann's Map
## scene: ch5_plane
Here is the one new ingredient we need. Normally, numbers [[line]]live on a line. But by Riemann's time, mathematicians had learned to use numbers that live on a [[plane]]flat plane, like points on a map. You can go [[rightleft]]right and left, as usual, but you can also go [[updown]]up and down. These are called [[complex]]complex numbers. For this video, all you need to know is that you can [[add]]add and multiply points on this map, and everything works out [[consistent]]consistently.

## scene: ch5_colors
So Riemann asked: what happens if we set the [[dial]]dial s to a point on the map, instead of a point on the line?

Every point we [[feed]]feed in gives back another point. That's [[hard]]hard to show in one picture, so here's a trick. We draw a [[grid]]grid of lines on the input map, and let the zeta function [[carry]]carry every line to where its outputs land. The straight grid [[bends]]bends into a new shape, and that shape is the picture of the function.

## scene: ch5_wall
On the [[right]]right-hand part of the map, the sum settles down, and the grid lands on smooth, calm curves. But as we [[left]]move left towards the vertical line [[one]]through one, the sum [[stops]]stops settling down, and the lines fly off. Past that line, [[broken]]Euler's sum simply doesn't work. It's like the map [[runs_out]]runs out.

## scene: ch5_continue
But here is something special about functions like this one. Their picture is so [[rigid]]rigid that if you know it on any [[small]]small region, there is only [[one]]one smooth way to continue it. Mathematicians call this [[analytic]]analytic continuation. It's a bit like seeing [[circle]]part of a perfect circle. You know exactly [[rest]]where the rest of it goes.

Riemann found that [[unique]]unique continuation. The lines carry on smoothly past the wall, and the zeta function is defined on the [[whole]]whole map, except for [[pole]]one single point. The new part is [[notsum]]not given by Euler's sum anymore. The real proof needs [[careful]]careful mathematics, but the result is a [[theorem]]theorem.

## scene: ch5_zeros
Now, on this full map, we look for very special places: the points where the zeta function gives [[zero]]exactly zero. Those are the inputs that land [[meet]]right on the center of the output map.

Riemann also found a [[mirror]]remarkable rule, a kind of mirror. It ties the value of zeta at any point s to its value at [[reflect]]one minus s, the point reflected through one half. [[formula]]Here it is. You don't need every piece. Look at [[sine]]this sine. A sine wave crosses zero again and again, and this one is zero at [[two]]negative two, [[four]]negative four, [[six]]negative six, and so on. So at those points, the whole right side is [[vanish]]zero, and so is zeta. On the positive side, [[cancel]]another piece blows up exactly where the sine is zero, and the two cancel out. The zeros on the left are called the [[trivial]]trivial zeros, and they're well understood.

## scene: ch5_strip
But the interesting zeros all live in a [[band]]narrow band, between zero and one. And here is the strange thing. Every single one we've ever found sits [[line]]exactly on the center line of that band, the vertical line through [[half]]one half.

The [[first]]first one is about fourteen point one three units up. Then [[second]]twenty one point zero two. Then [[third]]twenty five point zero one. They [[forever]]keep going, forever, climbing the line.

## scene: ch5_statement
And now I can tell you the Riemann hypothesis in its original form. It says that [[all]]all of the interesting zeros of the zeta function lie [[exactly]]exactly on this line. [[strays]]Not one of them strays off it.

[[whole]]That's it. That's the whole statement. But I promised you it was about [[primes]]primes, and about [[roots]]square roots. So what do these points on a map have to do with the [[staircase]]staircase of primes? This is the [[beautiful]]most beautiful part. [[pause 3.5]]

# chapter: The Music of the Primes
## scene: ch6_formula
Riemann discovered something astonishing. The [[zeros]]zeros of the zeta function can be used to [[build]]build the prime staircase. [[exactly]]Exactly. We'll use a slightly [[different]]different version of the staircase, one that makes the formula cleaner, but the steps are still [[primes]]at the primes, plus a few small extra steps at prime powers, like [[four]]four, [[eight]]eight, and [[nine]]nine.

## scene: ch6_chord
But how can smooth waves ever make [[sharp]]sharp steps? Here's the idea. Start with one [[sine]]smooth wave. Add a [[second]]smaller, faster wave, then a [[third]]third. Each new wave fixes a little more, and the sum [[corners]]sharpens into a step, with crisp corners. It's like a [[chord]]chord on a piano: a few pure notes, played together, make a richer sound. Riemann's formula does the same thing. [[each]]Each zero gives one wave, and [[together]]together they build the steps of the primes.

## scene: ch6_wave_origin
So where does each wave [[where]]come from? Riemann's formula hands every zero one simple [[term]]term: x to the power rho, over rho. Pair a zero with its [[pair]]mirror image, and the two terms combine into a [[wave]]real wave, with three parts. A [[size]]fixed number for each zero, which sets its size. The [[sqrt]]square root of x, so the wave slowly grows. That [[half]]one half is the center line again. And a [[cosine]]cosine, whose speed is set by the zero's height. The logarithm of x grows [[slow]]slowly, so the wiggles [[stretch]]slowly stretch out as we go.

## scene: ch6_start
Start with a [[smooth]]smooth line, without any steps. This is the prediction you'd make with [[nozeros]]no zeros at all. It's [[gauss]]Gauss's idea again, the smooth average.

## scene: ch6_first_wave
Now take the [[first]]first zero, fourteen point one three. It contributes a [[wave]]wave. Its [[height]]height above the center line sets how fast the wave wiggles. Let's [[add]]add that wave to the smooth line. [[look]]Look. The curve starts to [[bend]]bend toward the steps.

## scene: ch6_more_waves
Add the [[second]]second zero's wave, and the [[third]]third, and the [[fifth]]fifth. [[ten]]Ten waves. [[twenty]]Twenty. [[hundred]]One hundred. With every zero, the curve [[hugs]]hugs the staircase more closely. The steps [[sharpen]]sharpen, right where the primes are.

## scene: ch6_music
This is what people mean by the [[music]]music of the primes. Each zero is a [[note]]pure note. The primes are the [[chord]]chord you get when all the notes play together. The [[pitch]]height of each zero sets its pitch. And the [[loud]]distance from the center line sets how loud the note grows as we go further out.

## scene: ch6_loudness
And now everything clicks together. A zero sitting [[online]]on the center line, at one half, makes a wave whose size grows like the [[sqrt]]square root of x. That's exactly the [[coin]]coin flip rate we saw earlier.

But imagine a single [[rogue]]rogue zero, sitting off the line, at say zero point seven. Its wave would grow like [[faster]]x to the power zero point seven, much faster than a square root. As we go [[further]]further out, that one note would [[drown]]drown out all the others. The primes would [[bunch]]bunch up and thin out in big, lopsided waves, and the [[error]]error in Gauss's guess would be far bigger than a square root.

## scene: ch6_equivalence
So the two forms of the Riemann hypothesis are really the [[same]]same statement, seen from two sides. All the [[zeros]]zeros on the line means all the notes have the [[loudness]]same loudness. And all the same loudness means the primes [[stray]]stray from Gauss's curve no more than coin flips do. One is a statement about a [[map]]map. The other is a statement about [[counting]]counting. Riemann's formula is the [[bridge]]bridge between them. Which leaves only one question. Is it [[true]]actually true? [[pause 3.5]]

# chapter: The Complete Picture
## scene: ch7_evidence
Here is what [[know]]we know.

We know there are [[hardy]]infinitely many zeros on the line. That was proved in 1914 by G H Hardy. We know that [[fortyone]]more than forty one percent of all the zeros are on the line. That was proved much later, in 2020. And [[trillion]]computers have checked every zero up to a height of three trillion, rigorously. That's [[twelve]]more than twelve trillion zeros, and every single one is [[online]]exactly on the line.

## scene: ch7_not_proof
But a check, however large, is [[notproof]]not a proof. There are [[infinite]]infinitely many zeros, and three trillion is nothing compared to infinity. Number theory has been [[fooled]]fooled before. For a long time, every check suggested that Gauss's curve [[over]]always overestimates the number of primes. In 1914, [[littlewood]]John Littlewood proved that this [[fails]]eventually fails, at numbers far beyond anything anyone has checked.

So for a century and a half, the Riemann hypothesis remained a [[conjecture]]conjecture. A very [[supported]]well-supported one, but still a conjecture.

## scene: ch7_why_care
Why does it matter? [[hundreds]]Hundreds of results in mathematics begin with the words, [[assume]]assume the Riemann hypothesis. If it's [[true]]true, they all become theorems at once. Proving it would also tell us, in a precise way, that the primes contain [[structure]]no hidden structure beyond what we already see.

## scene: ch7_news
In [[nov]]November 2026, mathematician [[alpoge]]Levent Alpöge, working with Anthropic's AI [[claude]]Claude, posted a proof of the Riemann hypothesis and of its [[cousin]]cousin for Dirichlet L-functions. It's written in [[lean]]Lean, a language computers check line by line. In [[dec]]December, OpenAI posted a claimed proof of the version for [[dedekind]]Dedekind zeta functions. The computer [[checks]]checks passed. But [[understands]]no one fully understands these proofs yet, they haven't been [[peer]]peer reviewed, and the [[prize]]prize hasn't been awarded. For now the honest label is: [[claimed]]claimed, [[machine]]machine-checked, [[notyet]]not yet understood.

## scene: ch7_recap
Let's put the [[whole]]whole picture together. The primes look [[wild]]wild up close. From [[far]]far away, they follow Gauss's smooth curve, and that's a theorem. The real question is how far they [[wander]]wander from it. [[euler]]Euler's zeta function links the primes to all the whole numbers. Riemann extended it to the [[map]]whole map, and found that its zeros are [[notes]]notes that build the primes. If every zero sits on the [[line]]center line, every note grows at the same gentle rate, and the primes are as [[even]]evenly spread as coin flips. [[rh]]That's the Riemann hypothesis.

## scene: ch7_close
A [[sentence]]single sentence, written in 1859, that nobody could prove for a hundred and sixty seven years. Now a proof may finally exist, and the work of understanding it has [[begun]]only just begun. [[maybe]]Maybe someone watching this will be one of the people who finally explains why it's true.
