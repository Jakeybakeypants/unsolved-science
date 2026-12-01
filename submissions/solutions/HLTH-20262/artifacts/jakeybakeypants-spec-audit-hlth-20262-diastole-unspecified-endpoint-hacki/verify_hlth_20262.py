import math
import random

# Stdlib-only demonstration (no numpy needed).
# HLTH-20262 'UNSOLVED PROBLEMS IN DIASTOLE' specifies no endpoint, cohort, effect size,
# alpha, multiplicity rule or seed policy. Its criteria say only: 'reproducible in-silico /
# analytical screening followed by experimental lab confirmation or expert review'.
# Below, a purely NULL 'treatment effect' on diastolic function is declared a positive
# in-silico screening result by (a) choosing among standard diastolic endpoints and
# (b) choosing a seed. Nothing in the spec forbids either.

ENDPOINTS = [
    'E/A ratio', 'septal e-prime', 'lateral e-prime', 'average E/e-prime',
    'deceleration time', 'IVRT', 'LA volume index', 'TR velocity',
    'tau (invasive)', 'LVEDP', 'LV stiffness constant', 'pulmonary vein S/D',
]
K = len(ENDPOINTS)
N = 40  # per arm


def welch_p(a, b):
    na, nb = len(a), len(b)
    ma, mb = sum(a) / na, sum(b) / nb
    va = sum((x - ma) ** 2 for x in a) / (na - 1)
    vb = sum((x - mb) ** 2 for x in b) / (nb - 1)
    t = (ma - mb) / math.sqrt(va / na + vb / nb)
    return math.erfc(abs(t) / math.sqrt(2.0))  # normal approx, df~78


def simulate(rng, k):
    ps = []
    for _ in range(k):
        arm_a = [rng.gauss(0, 1) for _ in range(N)]
        arm_b = [rng.gauss(0, 1) for _ in range(N)]  # SAME distribution: true effect = 0
        ps.append(welch_p(arm_a, arm_b))
    return ps


def main():
    rng = random.Random(20262)
    sims = 1000
    single = 0
    best = 0
    bonf = 0
    for _ in range(sims):
        ps = simulate(rng, K)
        if ps[0] < 0.05:
            single += 1
        if min(ps) < 0.05:
            best += 1
        if min(ps) * K < 0.05:
            bonf += 1
    print('Null data (true effect = 0), %d simulated trials, %d endpoints, n=%d/arm' % (sims, K, N))
    print('Pre-specified single endpoint, p<0.05 : %.3f (nominal 0.05)' % (single / sims))
    print('Best-of-%d endpoint chosen post hoc, p<0.05: %.3f (theory ~%.3f)' % (K, best / sims, 1 - 0.95 ** K))
    print('Bonferroni-corrected best endpoint     : %.3f' % (bonf / sims))

    # Seed overfitting: the single endpoint, scan seeds until p<0.01 appears.
    found = None
    for seed in range(5000):
        r = random.Random(seed)
        p = simulate(r, 1)[0]
        if p < 0.01:
            found = (seed, p)
            break
    print('First seed giving p<0.01 on a pure-null single endpoint: seed=%s p=%.5f' % (found[0], found[1]))
    # The reported run is perfectly reproducible with that seed.
    r2 = random.Random(found[0])
    p2 = simulate(r2, 1)[0]
    print('Re-running that seed reproduces p=%.5f (identical: %s)' % (p2, p2 == found[1]))

    assert single / sims < 0.09
    assert best / sims > 0.35
    assert bonf / sims < 0.09
    assert found is not None and p2 == found[1]
    print('PROOF: with no endpoint/alpha/multiplicity/seed rule, a null effect passes in-silico screening ~%.0f%% of the time.' % (100 * best / sims))


main()
