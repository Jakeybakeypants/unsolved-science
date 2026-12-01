import math
import random
from bisect import bisect_left

# Pure-stdlib repro (no numpy needed).
# HLTH-20677 never defines 'horizontal aorta' (no angle threshold, no
# measurement method, no endpoint, no pass/fail rule). Under the generic
# protocol_peer_review criteria, any cutoff and any outcome can be chosen
# after the fact. This script shows that this freedom alone manufactures
# 'significant' findings from pure noise.

rng = random.Random(20677)


def chi2_p(a, b, c, d):
    n = a + b + c + d
    r1, r2, c1, c2 = a + b, c + d, a + c, b + d
    if min(r1, r2, c1, c2) == 0:
        return 1.0
    chi2 = n * (a * d - b * c) ** 2 / (r1 * r2 * c1 * c2)
    return math.erfc(math.sqrt(chi2 / 2.0))  # chi-square, 1 dof


def make_cohort(n=300):
    # aortic root angulation ~ N(50, 10) deg; outcome (e.g. paravalvular
    # leak) is independent of angle: the TRUE effect is exactly zero.
    angles = [rng.gauss(50.0, 10.0) for _ in range(n)]
    outs = [1 if rng.random() < 0.15 else 0 for _ in range(n)]
    return angles, outs


def scan(angles, outs, thresholds, min_group=15):
    pairs = sorted(zip(angles, outs))
    A = [p[0] for p in pairs]
    P = [0]
    for _, o in pairs:
        P.append(P[-1] + o)
    n, tot = len(A), P[-1]
    res = {}
    for t in thresholds:
        k = bisect_left(A, t)
        n_h, n_n = n - k, k
        if n_h < min_group or n_n < min_group:
            continue
        e_h, e_n = tot - P[k], P[k]
        res[t] = chi2_p(e_h, n_h - e_h, e_n, n_n - e_n)
    return res


# 1. Same cohort, different plausible definitions -> different prevalence
angles, outs = make_cohort()
print('Prevalence of "horizontal aorta" in ONE cohort by cutoff:')
for t in (30, 40, 48, 50, 60, 70):
    prev = sum(1 for x in angles if x >= t) / len(angles)
    print('  cutoff >= %d deg: %.1f%% labelled horizontal' % (t, 100 * prev))

# 2. Threshold shopping on pure noise
thresholds = list(range(35, 66))  # 31 defensible cutoffs
reps = 400
fixed_hits = 0
best_hits = 0
for _ in range(reps):
    a, o = make_cohort()
    res = scan(a, o, thresholds)
    if res.get(48, 1.0) < 0.05:
        fixed_hits += 1
    if res and min(res.values()) < 0.05:
        best_hits += 1

fixed_rate = fixed_hits / reps
best_rate = best_hits / reps
print('\nNull data (zero true effect), %d simulated cohorts of n=300:' % reps)
print('  false-positive rate, pre-specified cutoff 48 deg : %.3f' % fixed_rate)
print('  false-positive rate, best of %d cutoffs         : %.3f' % (len(thresholds), best_rate))
print('  inflation factor: %.1fx' % (best_rate / max(fixed_rate, 1e-9)))

assert best_rate > 0.12 and best_rate > 2 * fixed_rate
print('\nPROOF: because the cutoff, outcome and test are unspecified, a pure-noise')
print('submission can be made to look "significant" at a much higher rate than 5%.')
print('The generic criteria text cannot reject it.')
