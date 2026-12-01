import math
import random
from statistics import NormalDist

# HLTH-20721 spec-audit repro (pure stdlib, no numpy/scipy).
# The spec names no primary endpoint, direction, timepoint, dataset or multiplicity rule.
# Stage 1 of the criteria ('in-silico / analytical screening') is therefore passed by
# ANY nominally significant (outcome, timepoint) pair. Simulate a drug with ZERO true effect.

CYTOKINES = ['IL-6', 'TNF-a', 'IL-1b', 'IL-10', 'CRP', 'IL-2', 'IFN-g', 'IL-8']
CORTISOL = ['serum_cortisol', 'salivary_cortisol', 'cortisol_awakening_resp']
ANHEDONIA = ['SHAPS', 'MADRS_item8', 'DARS']
TIMEPOINTS = ['24h', '4wk']
ENDPOINTS = [(o, t) for o in CYTOKINES + CORTISOL + ANHEDONIA for t in TIMEPOINTS]
K = len(ENDPOINTS)
N = 20          # per arm
TRIALS = 800
Z05 = NormalDist().inv_cdf(1 - 0.05 / 2)
ZBON = NormalDist().inv_cdf(1 - 0.05 / (2 * K))
SE = math.sqrt(2.0 / N)


def simulate(rho, seed):
    rng = random.Random(seed)
    any_sig = 0
    any_up = 0
    any_down = 0
    both = 0
    bonf = 0
    a = math.sqrt(rho)
    b = math.sqrt(1.0 - rho)
    for _ in range(TRIALS):
        # subject-level shared factor induces correlation between endpoints
        com = [[rng.gauss(0, 1) for _ in range(N)] for _ in range(2)]
        up = down = False
        bsig = False
        for _k in range(K):
            m = []
            for arm in range(2):
                s = 0.0
                for i in range(N):
                    s += a * com[arm][i] + b * rng.gauss(0, 1)
                m.append(s / N)
            z = (m[1] - m[0]) / SE   # unit variance known => exact null z
            if z > Z05:
                up = True
            if z < -Z05:
                down = True
            if abs(z) > ZBON:
                bsig = True
        any_sig += (up or down)
        any_up += up
        any_down += down
        both += (up and down)
        bonf += bsig
    return (any_sig / TRIALS, any_up / TRIALS, any_down / TRIALS, both / TRIALS, bonf / TRIALS)


print('Endpoints that the spec allows as the answer to the open question: K =', K)
print('Analytical P(at least one p<0.05 | global null, independent) = %.3f' % (1 - 0.95 ** K))
print('True effect of esketamine in every simulated trial: EXACTLY ZERO')
results = {}
for rho, seed in ((0.0, 20721), (0.5, 20722)):
    r = simulate(rho, seed)
    results[rho] = r
    print('rho=%.1f: stage-1 PASS rate=%.3f | any sig increase=%.3f | any sig decrease=%.3f | BOTH directions=%.3f | Bonferroni pass=%.3f' % ((rho,) + r))

# Same null data can be reported as 'esketamine raises X' or 'esketamine lowers Y'.
assert 0.68 < results[0.0][0] < 0.84, results[0.0]
assert results[0.5][0] > 0.30, results[0.5]
assert results[0.0][3] > 0.2, results[0.0]
assert results[0.0][4] < 0.09, results[0.0]
print('PROOF: with a pure-null drug, the unconstrained screening stage passes in about %.0f%% of trials (nominal 5%%);' % (100 * results[0.0][0]))
print('with a Bonferroni rule over the same K endpoints it passes in about %.0f%%.' % (100 * results[0.0][4]))
print('The criteria say nothing that forbids this, and stage 2 can be satisfied by expert review alone.')
