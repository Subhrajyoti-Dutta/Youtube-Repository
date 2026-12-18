# Claims register: The Riemann Hypothesis

Status: **T** theorem (proved), **C** conjecture, **N** numerical evidence,
**I** illustration/analogy, **H** history. "Checked by" names the test in
`math/test_claims.py` or the source.

| ID | Claim (as said) | Status | Checked by | Source |
|----|-----------------|--------|------------|--------|
| 1 | Infinitely many primes; multiply a list, add one | T | classical | [1] |
| 2 | 19 numbers with no prime between 887 and 907 | N | test_prime_gap_887_907 | computed |
| 3 | pi(100)=25, pi(1000)=168, pi(10^6)=78,498 | N | test_prime_counts_match_published_table | OEIS A006880 [2] |
| 4 | Gauss (~1792, as a teenager) counted primes in blocks of 1000 | H | | [3] |
| 5 | Near 10^3, 10^6, 10^9, 10^12 about 1 in 7, 14, 21, 28 is prime | N | test_density_one_in_7_14_21_28 | computed |
| 6 | li(10^6) off by ~130; li(10^8) off by ~750 | N | test_quoted_li_errors | computed (mpmath) |
| 7 | Prime number theorem, 1896, Hadamard and de la Vallée Poussin, using Riemann's ideas | T/H | | [3] |
| 8 | Coin flips: typical distance after n flips is about sqrt(n) | T (stated as analogy for primes: I) | standard | [4] |
| 9 | RH is equivalent to: error of li(x) grows like sqrt(x) log x | T (equivalence; von Koch 1901) | | [5] |
| 10 | Error stays inside sqrt(x) log x / (8 pi) up to 10^8 | N | test_li_beats_x_over_logx_and_error_within_rh_bound | Schoenfeld 1976 [5] |
| 11 | 1 + 1/2 + 1/3 + ... grows forever (known in the Middle Ages, Oresme) | T/H | | [4] |
| 12 | 1 + 1/4 + 1/9 + ... = pi^2/6 (Euler, 1734) | T | test_basel_and_euler_product | [4] |
| 13 | Euler product over primes equals the sum (unique factorization) | T | test_basel_and_euler_product | [4] |
| 14 | Sum works only right of the line through 1; unique continuation to the whole plane except s=1 | T (picture is I) | | [3][6] |
| 15 | Trivial zeros at -2, -4, -6, ... | T | test_basel_and_euler_product | [6] |
| 16 | Nontrivial zeros lie in the strip between 0 and 1 | T | | [6] |
| 17 | First zeros at heights 14.13, 21.02, 25.01 on the line through 1/2 | N | test_first_zeros_match_odlyzko_tables | Odlyzko tables [7] |
| 18 | RH: all nontrivial zeros on the line through 1/2 | C | | [6] |
| 19 | Zeros rebuild the prime staircase (explicit formula, psi version) | T (finite sums shown are N) | test_waves_rebuild_the_staircase | [3][6] |
| 20 | Zero at real part a gives a wave growing like x^a | T | | [6] |
| 21 | Infinitely many zeros on the line (Hardy, 1914) | T | | [6] |
| 22 | More than 41% of zeros on the line (Pratt, Robles, Zaharescu, Zeindler, 2020; Conrey 1989 had 40%; not Hardy) | T | | [8] |
| 23 | RH verified up to height 3x10^12 (Platt & Trudgian, 2021), more than 12 trillion zeros | N | test_number_of_verified_zeros | [9] |
| 24 | Littlewood (1914): li(x) - pi(x) changes sign infinitely often | T | | [3] |
| 25 | $1M Clay Millennium Prize | H | | [10] |
| 26 | Riemann's 1859 paper is 8 pages; he called it "very likely" | H | | [11] |

## Sources
- [1] Euclid, Elements, Book IX, Proposition 20
- [2] OEIS A006880, Number of primes < 10^n, https://oeis.org/A006880
- [3] H. M. Edwards, Riemann's Zeta Function, Academic Press, 1974
- [4] Standard results; see e.g. W. Dunham, Euler: The Master of Us All, MAA, 1999
- [5] L. Schoenfeld, Sharper bounds for the Chebyshev functions θ(x) and ψ(x) II, Math. Comp. 30 (1976)
- [6] E. Bombieri, The Riemann Hypothesis (official Clay problem description), Clay Mathematics Institute, 2000
- [7] A. Odlyzko, Tables of zeros of the Riemann zeta function, https://www-users.cse.umn.edu/~odlyzko/zeta_tables/
- [8] K. Pratt, N. Robles, A. Zaharescu, D. Zeindler, More than five-twelfths of the zeros of ζ are on the critical line, Res. Math. Sci. 7 (2020)
- [9] D. Platt, T. Trudgian, The Riemann hypothesis is true up to 3·10^12, Bull. London Math. Soc. 53 (2021), arXiv:2004.09765
- [10] Clay Mathematics Institute, Millennium Prize Problems, https://www.claymath.org/millennium-problems/
- [11] B. Riemann, Ueber die Anzahl der Primzahlen unter einer gegebenen Grösse, 1859
