import math
import random
from functools import lru_cache

# Stdlib-only demo. HLTH-20599 gives no primary endpoint, no size cutoff for 'giant',
# no comparator and no sample size. Under a TRUE NULL (embolization == surgery on every
# endpoint) a contributor who may pick the endpoint and the 'giant' cutoff after seeing
# the data reaches 'significance' far more often than the nominal 5%.

@lru_cache(maxsize=None)
def fisher(n1, x1, n2, x2):
    n = n1 + n2
    k = x1 + x2
    lo = max(0, k - n2)
    hi = min(k, n1)
    denom = math.comb(n, k)
    def pr(j):
        return math.comb(n1, j) * math.comb(n2, k - j) / denom
    p0 = pr(x1)
    return min(1.0, sum(pr(j) for j in range(lo, hi + 1) if pr(j) <= p0 * (1 + 1e-9)))

ENDPOINTS = ['technical_success', 'rupture', 'mortality', 'reintervention', 'splenic_infarction', 'major_complication']
CUTOFFS = [2.0, 3.0, 4.0, 5.0]  # competing literature definitions of 'giant' (cm)
N_ARM = 40
P_EVENT = 0.15  # identical in both arms => null is true
MIN_GROUP = 5

def make_arm(rng):
    arm = []
    for _ in range(N_ARM):
        size = rng.uniform(2.0, 8.0)
        ev = [rng.random() < P_EVENT for _ in ENDPOINTS]
        arm.append((size, ev))
    return arm

def pval(a, b, e, c):
    ga = [p for p in a if p[0] >= c]
    gb = [p for p in b if p[0] >= c]
    if len(ga) < MIN_GROUP or len(gb) < MIN_GROUP:
        return 1.0
    xa = sum(1 for p in ga if p[1][e])
    xb = sum(1 for p in gb if p[1][e])
    return fisher(len(ga), xa, len(gb), xb)

def run(seed, trials):
    rng = random.Random(seed)
    pre_hits = 0
    flex_hits = 0
    for _ in range(trials):
        a = make_arm(rng)
        b = make_arm(rng)
        pre = pval(a, b, 0, CUTOFFS[0])  # single prespecified test
        flex = min(pval(a, b, e, c) for e in range(len(ENDPOINTS)) for c in CUTOFFS)
        pre_hits += pre < 0.05
        flex_hits += flex < 0.05
    return pre_hits / trials, flex_hits / trials

def main():
    trials = 1500
    n_tests = len(ENDPOINTS) * len(CUTOFFS)
    print('Null world: embolization and surgery have identical event rates (%.2f) on all %d endpoints' % (P_EVENT, len(ENDPOINTS)))
    print('Free choices left open by the spec: %d endpoints x %d giant-cutoffs = %d analyses' % (len(ENDPOINTS), len(CUTOFFS), n_tests))
    pres = []
    flexs = []
    for seed in (11, 22, 33):
        pre, flex = run(seed, trials)
        pres.append(pre)
        flexs.append(flex)
        print('seed=%d  prespecified FPR=%.3f  flexible-analysis FPR=%.3f' % (seed, pre, flex))
    pre_m = sum(pres) / len(pres)
    flex_m = sum(flexs) / len(flexs)
    print('MEAN prespecified FPR = %.3f (nominal <= 0.05)' % pre_m)
    print('MEAN flexible FPR     = %.3f (inflation x%.1f)' % (flex_m, flex_m / max(pre_m, 1e-9)))
    assert pre_m <= 0.06
    assert flex_m > 0.15
    assert min(flexs) > 0.15
    print('PROOF: with no fixed endpoint or cutoff, a null effect is reported as significant in about %.0f%% of trials,' % (100 * flex_m))
    print('and the tier3 protocol_peer_review criteria contain no rule that rejects it.')

main()
