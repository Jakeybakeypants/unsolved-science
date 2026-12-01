import math
import random
import statistics
from functools import lru_cache

# Stdlib-only demo. HLTH-20717 gives no primary endpoint, population, comparator,
# sample size, alpha, or multiplicity rule. We simulate a NULL psychodrama-vs-control
# smoking-cessation trial (true quit rate identical in both arms) and show:
#  (1) endpoint-shopping inflates false positives well above a pre-specified endpoint,
#  (2) a fixed seed can be found that 'confirms' efficacy of a null intervention,
#  (3) at a plausible small-trial size, a real effect is mostly undetected, so 'insufficient
#      data' and 'no effect' cannot be distinguished by the stated criteria.

N = 30          # participants per arm
P = 0.15        # null quit rate in both arms
RHO = 0.3       # correlation among alternative endpoint definitions
K = 5           # e.g. 7-day PPA, continuous abstinence, CO-verified, self-report, cigs/day<50%
nd = statistics.NormalDist()


@lru_cache(maxsize=None)
def fisher(a, b):
    k = a + b
    denom = math.comb(2 * N, k)
    lo, hi = max(0, k - N), min(N, k)

    def pr(x):
        return math.comb(N, x) * math.comb(N, k - x) / denom

    p0 = pr(a)
    return min(1.0, sum(pr(x) for x in range(lo, hi + 1) if pr(x) <= p0 * (1 + 1e-9)))


def arm_counts(rng, thr):
    counts = [0] * K
    s1, s2 = math.sqrt(RHO), math.sqrt(1 - RHO)
    for _ in range(N):
        z = rng.gauss(0, 1)
        for j in range(K):
            if s1 * z + s2 * rng.gauss(0, 1) < thr:
                counts[j] += 1
    return counts


def trial(rng, pa, pb):
    ca = arm_counts(rng, nd.inv_cdf(pa))
    cb = arm_counts(rng, nd.inv_cdf(pb))
    return [fisher(ca[j], cb[j]) for j in range(K)]


def main():
    rng = random.Random(12345)
    T = 2000
    single = anyk = discord = 0
    for _ in range(T):
        ps = trial(rng, P, P)
        sig = [p < 0.05 for p in ps]
        single += sig[0]
        anyk += any(sig)
        discord += (any(sig) and not all(sig))
    print("NULL trials: n=%d/arm, true quit rate %.2f in both arms, %d simulated trials" % (N, P, T))
    print("False-positive rate, ONE pre-specified endpoint : %.3f" % (single / T))
    print("False-positive rate, ANY of %d endpoint choices  : %.3f" % (K, anyk / T))
    print("Trials where endpoint choice flips the verdict   : %.3f" % (discord / T))

    # (2) fixed-seed overfitting: find a seed where the null intervention 'works'
    found = None
    for seed in range(5000):
        r = random.Random(seed)
        if trial(r, P, P)[0] < 0.05:
            found = seed
            break
    print("First seed giving p<0.05 for a NULL intervention (endpoint 0): %s" % found)

    # (3) power for a real but modest effect (15%% -> 25%% quit) at this sample size
    r = random.Random(7)
    M = 1000
    hits = sum(trial(r, 0.15, 0.25)[0] < 0.05 for _ in range(M))
    power = hits / M
    print("Power to detect real 15%% vs 25%% quit rate at n=%d/arm: %.3f" % (N, power))

    inflation = (anyk / T) / max(single / T, 1e-9)
    print("Inflation factor from endpoint shopping: %.2fx" % inflation)

    assert found is not None
    assert inflation > 1.5
    assert anyk / T > 0.05
    assert power < 0.35
    print("PROOF OK: spec admits endpoint shopping, seed overfitting, and cannot separate 'no effect' from 'insufficient data'.")


main()
