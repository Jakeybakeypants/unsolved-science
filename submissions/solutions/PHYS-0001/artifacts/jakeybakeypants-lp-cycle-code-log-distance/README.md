# (2,4) lifted-product codes at weight 6: distance is O(log n) over every finite group

PHYS-0001, milestone M3 route "non-abelian lifted product". Result: a barrier, not the milestone.

## What is here

| File | What it is |
|---|---|
| `proof.md` | The proofs: Theorem 1 (short codewords of a factor give logical operators), Theorem 2 (d <= 3.42 log2 n + 1 for all (2,4) lifted products), Corollary 3 (weight <= 6 and design rate >= 0.15 force that class), Proposition 4 (bounded distance when G has an abelian subgroup of bounded index). Hand-checked, not machine-checked. |
| `lp_cycle.py` | Builds the codes, computes the bound t* and a logical operator that attains it, and exact distances. Python standard library and a C compiler. |
| `cluster_search.c` | Exhaustive distance search, reused from our earlier submission `jakeybakeypants-m3-weight6-rate-barrier` with a new `main()`. |
| `results.json` | Everything the commands below wrote. |

## Reproduce (from this folder; fixed seeds; one process)

    python3 lp_cycle.py selftest              # 5 s    rebuilds the merged [[1100,226,8]] code row for row
    python3 lp_cycle.py theorem-check 400     # 25 s   400 random codes, exact distances vs t*
    python3 lp_cycle.py scan bouquet 300 150  # 15 s
    python3 lp_cycle.py scan dipole 300 150   # 1.5 min
    python3 lp_cycle.py best bouquet 300 30 60   # 1.5 min
    python3 lp_cycle.py best dipole 300 30 60    # 6.5 min
    python3 lp_cycle.py crosscheck            # 10 s
    python3 lp_cycle.py fit; python3 lp_cycle.py table

Times are from a shared 4-core cloud machine on 2026-11-30.

## The codes

All have check weight exactly 6 and rate >= 0.2. "1x2" is LP([1+s1, 1+s2], [1+t1, 1+t2]) with n = 5 l;
"2x4" is the shape of the merged phase-shift-lab code (two rows, four columns, single group elements),
n = 20 l. Z_p:Z_q is the semidirect product, D_m the dihedral group of order 2m.
For each group, `best` draws 300 random voltage sets, keeps the six with the best girth and t*, and
computes the exact distance of up to 30 pairs (A, B); the row is the best code found. That is a random
search, so a row is a lower bound on what the group can do, not its optimum. The three rows marked
Z18:Z6, Z77:Z5 and Z44:Z10 are the codes of the open pull request 1359 (sefikaozturk), rebuilt here from the
parameters in its description; they are better than what our search found at similar sizes.

Every distance in the table is exact (exhaustive search, both sectors). t* is the proved upper bound of
proof.md for that code; the last two columns are the general bound of Theorem 2 and sqrt n.

| base | group | l | n | k | rate | girth A, B | t* (Z, X) | d (exact) | 3.42 log2 n + 1 | sqrt n |
|---|---|---|---|---|---|---|---|---|---|---|
| 1x2 | Z31 | 31 | 155 | 35 | 0.2258 | 4, 4 | 4, 4 | 4 | 25.9 | 12.4 |
| 1x2 | Z63 | 63 | 315 | 67 | 0.2127 | 4, 4 | 4, 4 | 4 | 29.4 | 17.7 |
| 1x2 | Z127 | 127 | 635 | 131 | 0.2063 | 4, 4 | 4, 4 | 4 | 32.8 | 25.2 |
| 1x2 | Z255 | 255 | 1275 | 259 | 0.2031 | 4, 4 | 4, 4 | 4 | 36.3 | 35.7 |
| 1x2 | Z5xZ5 | 25 | 125 | 29 | 0.232 | 4, 4 | 4, 4 | 4 | 24.8 | 11.2 |
| 1x2 | Z9xZ9 | 81 | 405 | 85 | 0.2099 | 4, 4 | 4, 4 | 4 | 30.6 | 20.1 |
| 1x2 | Z15xZ15 | 225 | 1125 | 229 | 0.2036 | 4, 4 | 4, 4 | 4 | 35.7 | 33.5 |
| 1x2 | D7 | 14 | 70 | 18 | 0.2571 | 2, 2 | 4, 2 | 2 | 22.0 | 8.4 |
| 1x2 | D15 | 30 | 150 | 34 | 0.2267 | 2, 2 | 4, 4 | 2 | 25.7 | 12.2 |
| 1x2 | D31 | 62 | 310 | 66 | 0.2129 | 2, 2 | 4, 4 | 2 | 29.3 | 17.6 |
| 1x2 | D63 | 126 | 630 | 130 | 0.2063 | 2, 2 | 4, 4 | 2 | 32.8 | 25.1 |
| 1x2 | D127 | 254 | 1270 | 258 | 0.2031 | 2, 2 | 4, 2 | 2 | 36.3 | 35.6 |
| 1x2 | Z7:Z3(r=2) | 21 | 105 | 25 | 0.2381 | 3, 3 | 5, 3 | 3 | 24.0 | 10.2 |
| 1x2 | Z13:Z3(r=3) | 39 | 195 | 43 | 0.2205 | 3, 3 | 3, 6 | 3 | 27.0 | 14.0 |
| 1x2 | Z11:Z5(r=3) | 55 | 275 | 59 | 0.2145 | 5, 5 | 5, 6 | 5 | 28.7 | 16.6 |
| 1x2 | Z19:Z3(r=7) | 57 | 285 | 61 | 0.214 | 3, 3 | 3, 3 | 3 | 28.9 | 16.9 |
| 1x2 | Z13:Z4(r=5) | 52 | 260 | 56 | 0.2154 | 4, 4 | 6, 4 | 4 | 28.4 | 16.1 |
| 1x2 | Z17:Z4(r=4) | 68 | 340 | 72 | 0.2118 | 4, 4 | 4, 4 | 4 | 29.8 | 18.4 |
| 1x2 | Z31:Z5(r=2) | 155 | 775 | 159 | 0.2052 | 5, 5 | 8, 7 | 5 | 33.8 | 27.8 |
| 1x2 | Z29:Z7(r=7) | 203 | 1015 | 207 | 0.2039 | 7, 7 | 8, 7 | 7 | 35.2 | 31.9 |
| 1x2 | Z43:Z7(r=4) | 301 | 1505 | 305 | 0.2027 | 7, 7 | 7, 7 | 7 | 37.1 | 38.8 |
| 1x2 | SL(2,3) | 24 | 120 | 28 | 0.2333 | 5, 5 | 5, 5 | 3 | 24.6 | 11.0 |
| 1x2 | SL(2,5) | 120 | 600 | 124 | 0.2067 | 6, 6 | 7, 6 | 6 | 32.6 | 24.5 |
| 1x2 | SL(2,7) | 336 | 1680 | 340 | 0.2024 | 8, 8 | 8, 8 | 7 | 37.6 | 41.0 |
| 1x2 | Z18:Z6(r=7) | 108 | 540 | 112 | 0.2074 | 8, 8 | 8, 8 | 8 | 32.0 | 23.2 |
| 1x2 | Z77:Z5(r=15) | 385 | 1925 | 389 | 0.2021 | 9, 9 | 9, 9 | 9 | 38.3 | 43.9 |
| 1x2 | Z44:Z10(r=25) | 440 | 2200 | 444 | 0.2018 | 10, 10 | 10, 10 | 10 | 39.0 | 46.9 |
| 2x4 | Z31 | 31 | 620 | 130 | 0.2097 | 6, 6 | 6, 6 | 6 | 32.7 | 24.9 |
| 2x4 | Z63 | 63 | 1260 | 258 | 0.2048 | 6, 6 | 6, 6 | 6 | 36.2 | 35.5 |
| 2x4 | Z127 | 127 | 2540 | 514 | 0.2024 | 6, 6 | 6, 6 | 6 | 39.7 | 50.4 |
| 2x4 | Z255 | 255 | 5100 | 1026 | 0.2012 | 6, 6 | 6, 6 | 6 | 43.1 | 71.4 |
| 2x4 | Z5xZ5 | 25 | 500 | 106 | 0.212 | 6, 6 | 6, 6 | 6 | 31.7 | 22.4 |
| 2x4 | Z9xZ9 | 81 | 1620 | 330 | 0.2037 | 6, 6 | 6, 6 | 6 | 37.5 | 40.2 |
| 2x4 | Z15xZ15 | 225 | 4500 | 906 | 0.2013 | 6, 6 | 6, 6 | 6 | 42.5 | 67.1 |
| 2x4 | D7 | 14 | 280 | 62 | 0.2214 | 4, 4 | 4, 4 | 4 | 28.8 | 16.7 |
| 2x4 | D15 | 30 | 600 | 126 | 0.21 | 4, 4 | 4, 4 | 4 | 32.6 | 24.5 |
| 2x4 | D31 | 62 | 1240 | 254 | 0.2048 | 4, 4 | 4, 4 | 4 | 36.1 | 35.2 |
| 2x4 | D63 | 126 | 2520 | 510 | 0.2024 | 4, 4 | 4, 4 | 4 | 39.6 | 50.2 |
| 2x4 | D127 | 254 | 5080 | 1022 | 0.2012 | 4, 4 | 4, 4 | 4 | 43.1 | 71.3 |
| 2x4 | Z7:Z3(r=2) | 21 | 420 | 90 | 0.2143 | 6, 6 | 6, 6 | 6 | 30.8 | 20.5 |
| 2x4 | Z13:Z3(r=3) | 39 | 780 | 162 | 0.2077 | 6, 6 | 6, 6 | 6 | 33.9 | 27.9 |
| 2x4 | Z11:Z5(r=3) | 55 | 1100 | 226 | 0.2055 | 8, 8 | 8, 8 | 8 | 35.6 | 33.2 |
| 2x4 | Z19:Z3(r=7) | 57 | 1140 | 234 | 0.2053 | 6, 6 | 6, 6 | 6 | 35.7 | 33.8 |
| 2x4 | Z13:Z4(r=5) | 52 | 1040 | 214 | 0.2058 | 6, 6 | 6, 6 | 6 | 35.3 | 32.2 |
| 2x4 | Z17:Z4(r=4) | 68 | 1360 | 278 | 0.2044 | 6, 6 | 8, 8 | 6 | 36.6 | 36.9 |
| 2x4 | Z31:Z5(r=2) | 155 | 3100 | 626 | 0.2019 | 8, 8 | 8, 8 | 8 | 40.7 | 55.7 |
| 2x4 | Z29:Z7(r=7) | 203 | 4060 | 818 | 0.2015 | 8, 8 | 8, 8 | 8 | 42.0 | 63.7 |
| 2x4 | Z43:Z7(r=4) | 301 | 6020 | 1210 | 0.201 | 8, 8 | 8, 8 | 8 | 43.9 | 77.6 |
| 2x4 | SL(2,3) | 24 | 480 | 102 | 0.2125 | 6, 6 | 6, 6 | 6 | 31.5 | 21.9 |
| 2x4 | SL(2,5) | 120 | 2400 | 486 | 0.2025 | 8, 8 | 8, 8 | 8 | 39.4 | 49.0 |
| 2x4 | SL(2,7) | 336 | 6720 | 1350 | 0.2009 | 8, 10 | 8, 10 | 8 | 44.5 | 82.0 |

## What the numbers say

* d <= t* in all 51 codes (and in 400 random ones), as proved. Usually d = min t* or one or two below.
* Abelian groups: d = 4 (1x2) and d = 6 (2x4) at every size from n = 125 to 5100. Dihedral groups: 2 and 4.
  This is Proposition 4: a plateau, proved.
* Z_p:Z_q and SL(2,p): d grows slowly, from 3 to 10 while n grows from 105 to 6720. Least-squares fits
  (`results.json`, key `fit`): for the 20 non-abelian 1x2 codes, d = a + (1.23 +- 0.28) log2 n, and a log-log
  fit gives d ~ n^(0.36 +- 0.10); for the 17 non-abelian 2x4 codes, slope 0.54 +- 0.27 per doubling and
  exponent 0.12 +- 0.07 (+- is one standard error; the points mix groups, and each is the best of a small
  random search, so the errors are underestimates). With d between 3 and 10 the data alone cannot tell
  log n from a small power of n: the residuals of the log fit and the sqrt fit are about equal. What
  excludes sqrt n is Theorem 2, not the fit. At n = 6720, sqrt n = 82 and the best distance found is 8.

## Relation to other PHYS-0001 work (checked 2026-11-30)

* Open pull request 2978 (SwordTM) proves in Lean that, for the 2 x 4 single-element ("monomial") base and
  under the hypothesis that certain quotients of the entries of A generate G, every cycle of one slice
  graph is a nontrivial logical operator, so d <= girth = O(log n) (the Moore bound step is a remark there,
  not formalized). That result came first and is machine-checked for its case. Theorem 1 here is a
  different argument (a dimension count instead of an invariance argument) and gives what 2978 does not:
  no generation hypothesis, any base shape m x n and any entries (so also the 1 x 2 binomial codes of pull
  request 1359, and irregular rows), the sharper per-code bound t*, the classification of Corollary 3, and
  the constant bound of Proposition 4 for abelian and nearly abelian groups. Without a hypothesis a single
  shortest cycle need not be a logical operator; what is always true is that some cycle of length <= t* is.
  Where the hypothesis of 2978 holds, its bound (the girth) is at least as strong as t*.
* The merged dead end of SwordTM (pull request 2915, groups of order 12 to 26, d <= 6, "the claim that the
  short cycle is always non-trivial is empirical") is explained by Theorem 1 and Proposition 4.
* Pull request 1359 (sefikaozturk) states without proof that its 1 x 2 family has d = O(log n); Theorem 2
  proves it. Its three codes are rebuilt by `lp_cycle.py crosscheck`: d = t* = 8, 9, 10.
* Our earlier hypergraph-product barrier (jakeybakeypants-m3-weight6-rate-barrier) is the case G = 1, with
  the true rate instead of the design rate.

## What is and is not proved

Proved (proof.md): every lifted product LP(A, B) over any finite group in which all columns of A and B have
weight 2 and all rows weight 4 has d <= 3.42 log2 n + 1; and every lifted product with check weight <= 6,
no row or column of weight below 2, and design rate (rate from counting checks) >= 0.15 is of this kind up
to slightly lighter rows, with d <= 5.3 log2 n + 1. So this class contains no family with d >= c sqrt n.

Not proved: M3. Not covered: lifted products whose rate comes from redundant checks instead of counting
(bivariate bicycle and two-block group-algebra codes are LP with 1 x 1 factors and design rate 0), other
lifts that are not lifted products (for example the cyclic "pair-partition" lifts of the open pull request
2114, which reports d = 15 at n = 1577), and weight-reduced codes. No lower bound on d is proved for any
family here.
