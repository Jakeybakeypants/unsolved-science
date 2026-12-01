import math
import random

SPEC = {
    'id': 'HLTH-20356',
    'title': 'Functional, non-ulcerative dyspepsia: current views, disputable and unsolved problems',
    'statement': 'Peer-reviewed open frontier (2004, 2 citations) in Medicine & Clinical Sciences > Gastroenterology & Hepatology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20356',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}


def part1_spec_content():
    text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
    required = [
        'threshold', 'metric', 'dataset', 'endpoint', 'seed', 'sample size',
        'control', 'placebo', 'rome', 'p-value', 'effect size', 'sensitivity',
        'specificity', 'cohort', 'primary outcome', 'alpha', 'power',
        'preregist', 'multiple', 'correction', 'inclusion', 'exclusion',
    ]
    found = [t for t in required if t in text]
    digits = sum(ch.isdigit() for ch in SPEC['criteria'])
    print('[1] Machine-checkable content in criteria + statement')
    print('    required elements checked :', len(required))
    print('    elements present          :', len(found), found)
    print('    digits in criteria        :', digits, '(no numeric threshold of any kind)')
    print('    verifier_repo             :', SPEC['verifier_repo'], '(pending, no code exists)')
    print('    adapter                   :', SPEC['adapter'], '(human review, no pass/fail function)')
    assert len(found) == 0 and digits == 0 and 'pending' in SPEC['verifier_repo']


def erfc_p(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def best_hit(seed, n_patients=40, n_features=100):
    rng = random.Random(seed)
    # pure noise: symptom score and candidate biomarkers are independent N(0,1)
    y = [rng.gauss(0, 1) for _ in range(n_patients)]
    my = sum(y) / n_patients
    syy = sum((v - my) ** 2 for v in y)
    best = (1.0, -1, 0.0)
    for j in range(n_features):
        x = [rng.gauss(0, 1) for _ in range(n_patients)]
        mx = sum(x) / n_patients
        sxx = sum((v - mx) ** 2 for v in x)
        sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
        r = sxy / math.sqrt(sxx * syy)
        z = math.atanh(r) * math.sqrt(n_patients - 3)
        p = erfc_p(z)
        if p < best[0]:
            best = (p, j, r)
    return best


def part2_null_screening():
    print('[2] In-silico stage on PURE NOISE (no true signal exists)')
    a = best_hit(20356)
    b = best_hit(20356)
    print('    run A (seed 20356): feature %d r=%.4f p=%.5f' % (a[1], a[2], a[0]))
    print('    run B (seed 20356): feature %d r=%.4f p=%.5f' % (b[1], b[2], b[0]))
    print('    bit-identical rerun -> "reproducible":', a == b)
    assert a == b
    trials = 150
    hits = 0
    for t in range(trials):
        p, _, _ = best_hit(1000 + t)
        if p < 0.05:
            hits += 1
    frac = hits / trials
    expected = 1 - 0.95 ** 100
    print('    null datasets with a nominally significant best feature: %d/%d = %.3f' % (hits, trials, frac))
    print('    analytic 1-0.95^100 = %.5f' % expected)
    assert frac > 0.9


def binom_tail(n, p, k0):
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(k0, n + 1))


def part3_uncontrolled_confirmation():
    # Placebo response in functional dyspepsia trials is commonly reported around 30-40%
    # (assumption taken from the literature, used only as an illustrative parameter).
    n = 100
    placebo_rate = 0.35
    print('[3] Stage-2 "confirmation" with no comparator or endpoint defined')
    for thr in (25, 30, 35):
        pr = binom_tail(n, placebo_rate, thr)
        print('    inert agent, n=%d, true response %.2f: P(observed responders >= %d) = %.3f' % (n, placebo_rate, thr, pr))
    assert binom_tail(n, placebo_rate, 30) > 0.8


if __name__ == '__main__':
    part1_spec_content()
    part2_null_screening()
    part3_uncontrolled_confirmation()
    print('CONCLUSION: the criteria contain no endpoint, threshold, dataset, comparator, or')
    print('multiplicity control, so a noise-only screen plus an uncontrolled lab or expert step satisfies them.')
