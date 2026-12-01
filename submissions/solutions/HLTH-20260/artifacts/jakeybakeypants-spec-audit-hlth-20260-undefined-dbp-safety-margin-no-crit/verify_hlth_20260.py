import math
import random

# HLTH-20260 spec-audit repro (stdlib only).
# The spec never defines (a) the SBP cutoff for 'systolic hypertension',
# (b) the DBP 'safety margin', or (c) any endpoint or acceptance test.
# Demo 1: the target condition's prevalence swings by >10x depending on the unstated cutoffs.
# Demo 2: with the DBP margin left free, a threshold search on pure null data
#         produces spurious 'J-curve' hits far above the nominal 5% rate.

rng = random.Random(20260)

# ---------- Demo 1: definition ambiguity ----------
N = 100000
sbp_cuts = [130, 140, 150, 160]
dbp_cuts = [60, 65, 70, 80]
counts = {(s, d): 0 for s in sbp_cuts for d in dbp_cuts}
for _ in range(N):
    sbp = rng.gauss(138, 19)
    dbp = 0.35 * (sbp - 138) + rng.gauss(80, 10)
    for s in sbp_cuts:
        if sbp >= s:
            for d in dbp_cuts:
                if dbp < d:
                    counts[(s, d)] += 1
print('Prevalence (per 100k) of "systolic hypertension with DBP below margin":')
print('SBP>=\\DBP<  ' + '  '.join('%7d' % d for d in dbp_cuts))
for s in sbp_cuts:
    print('%9d    ' % s + '  '.join('%7d' % counts[(s, d)] for d in dbp_cuts))
vals = list(counts.values())
ratio = max(vals) / max(min(vals), 1)
print('max/min prevalence ratio across spec-consistent definitions: %.1fx' % ratio)
assert ratio > 10

# ---------- Demo 2: free threshold => false positives on null data ----------
def chi2_p(a, b, c, d):
    n = a + b + c + d
    den = (a + b) * (c + d) * (a + c) * (b + d)
    if den == 0:
        return 1.0
    x = n * (a * d - b * c) ** 2 / den
    return math.erfc(math.sqrt(x / 2.0))

SIMS = 1000
NSUB = 800
LO, HI = 30, 120
thresholds = list(range(50, 81))   # any of these is a defensible 'safety margin'
fixed_t = 70                       # a single pre-declared margin
fixed_hits = 0
search_hits = 0
for _ in range(SIMS):
    ev = [0] * (HI + 1)
    tot = [0] * (HI + 1)
    for _ in range(NSUB):
        d = int(round(rng.gauss(78, 10)))
        d = min(max(d, LO), HI)
        tot[d] += 1
        if rng.random() < 0.10:   # outcome independent of DBP: TRUE null
            ev[d] += 1
    pe = [0] * (HI + 2)
    pt = [0] * (HI + 2)
    for i in range(HI + 1):
        pe[i + 1] = pe[i] + ev[i]
        pt[i + 1] = pt[i] + tot[i]
    E = pe[HI + 1]
    T = pt[HI + 1]
    best = 1.0
    fixed_p = 1.0
    for t in thresholds:
        low_t = pt[t]
        low_e = pe[t]
        high_t = T - low_t
        if low_t < 15 or high_t < 15:
            continue
        a = low_e
        b = low_t - low_e
        c = E - low_e
        dd = high_t - c
        p = chi2_p(a, b, c, dd)
        best = min(best, p)
        if t == fixed_t:
            fixed_p = p
    if fixed_p < 0.05:
        fixed_hits += 1
    if best < 0.05:
        search_hits += 1
fr_fixed = fixed_hits / SIMS
fr_search = search_hits / SIMS
print('Null data, pre-declared DBP margin (70): false-positive rate = %.3f' % fr_fixed)
print('Null data, free DBP margin search (50-80): false-positive rate = %.3f' % fr_search)
print('Inflation factor vs nominal 0.05: %.1fx' % (fr_search / 0.05))
assert fr_search > fr_fixed + 0.05
print('PROOF: unspecified SBP/DBP cutoffs and endpoint let prevalence vary >10x and let '
      'threshold-fishing pass a nominal 5%% test on pure noise; the protocol_peer_review '
      'adapter has no verifier to block either.')
