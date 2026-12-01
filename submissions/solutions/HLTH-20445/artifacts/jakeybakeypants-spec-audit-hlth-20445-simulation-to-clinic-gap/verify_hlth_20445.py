from itertools import product

STRATA = tuple(product((0, 1), repeat=2))
PATIENTS_PER_STRATUM = 100
TOTAL = PATIENTS_PER_STRATUM * len(STRATA)


def world(sign):
    return tuple(
        (x, s, PATIENTS_PER_STRATUM, 50 + 10 * (2 * x - 1) + 30 * sign * (2 * s - 1))
        for x, s in STRATA
    )


def observables(rows):
    return tuple((x, s, n) for x, s, n, _ in rows), sum(p for _, _, _, p in rows)


def correct(rule, rows):
    return sum(p if pred else n - p for pred, (_, _, n, p) in zip(rule, rows))


benchmark, alternative = world(1), world(-1)
baseline = tuple(x for x, _ in STRATA)
shortcut = tuple(s for _, s in STRATA)
assert observables(benchmark) == observables(alternative)
base_scores = tuple(correct(baseline, rows) for rows in (benchmark, alternative))
shortcut_scores = tuple(correct(shortcut, rows) for rows in (benchmark, alternative))
assert base_scores == (240, 240)
assert shortcut_scores == (320, 80)
paired_scores = [
    (correct(rule, benchmark), correct(rule, alternative))
    for rule in product((0, 1), repeat=len(STRATA))
]
assert max(a for a, b in paired_scores) == shortcut_scores[0]
assert max(a + b for a, b in paired_scores) == 480
assert max(min(a, b) for a, b in paired_scores) == 240
print('Both worlds: 400 cases, 50% label prevalence, and 100 cases in each of four feature strata.')
for label, base, candidate in zip(('Benchmark world', 'Alternative world'), base_scores, shortcut_scores):
    print(f'{label}: baseline {base / TOTAL:.1%}, shortcut {candidate / TOTAL:.1%}, margin {100 * (candidate - base) / TOTAL:+.1f} percentage points')
print('Across all 16 binary rules, best two-world mean and best worst-case accuracy are both 60.0%.')
print('Randomized rules cannot improve the worst-case bound: their two-world mean is a convex combination of deterministic means.')
