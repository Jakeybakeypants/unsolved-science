import math
import random
from itertools import product

# Pure stdlib (no numpy). Audit of HLTH-20342: the spec defines no primary endpoint,
# no reocclusion definition, no sample size, and no pass rule. The criteria text is
# 'in-silico screening followed by experimental lab confirmation OR expert review'.

def fisher(a, n1, b, n2):
    k = a + b
    N = n1 + n2
    if k == 0:
        return 1.0
    lo = max(0, k - n2)
    hi = min(k, n1)
    denom = math.comb(N, k)
    pobs = math.comb(n1, a) * math.comb(n2, b)
    tot = 0
    for i in range(lo, hi + 1):
        x = math.comb(n1, i) * math.comb(n2, k - i)
        if x <= pobs:
            tot += x
    return min(1.0, tot / denom)

TAU = 30.0 / -math.log(0.8)  # P(reocclusion within 30 d) = 0.20 in BOTH arms (null)

def patient(rng):
    anterior = rng.random() < 0.5
    t = -math.log(1.0 - rng.random()) * TAU
    clinical = (t <= 30) and (rng.random() < 0.4)
    death = rng.random() < 0.05
    return (anterior, t, clinical, death)

# Endpoint choices all plausibly 'coronary reocclusion' in a thrombolysis setting
ENDPOINTS = {}
for w in (1, 3, 7, 14, 30):
    ENDPOINTS['angio_reocclusion_%dd' % w] = (lambda p, w=w: p[1] <= w, None)
ENDPOINTS['clinical_reinfarction_30d'] = (lambda p: p[2], None)
ENDPOINTS['reinfarction_or_death_30d'] = (lambda p: p[2] or p[3], None)
for name, sel in (('anterior', True), ('inferior', False)):
    ENDPOINTS['angio_30d_' + name] = (lambda p: p[1] <= 30, sel)
    ENDPOINTS['clinical_' + name] = (lambda p: p[2], sel)

def pvals(arm_a, arm_b):
    out = {}
    for name, (f, sel) in ENDPOINTS.items():
        A = [p for p in arm_a if sel is None or p[0] == sel]
        B = [p for p in arm_b if sel is None or p[0] == sel]
        out[name] = fisher(sum(1 for p in A if f(p)), len(A), sum(1 for p in B if f(p)), len(B))
    return out

def main():
    rng = random.Random(20342)
    n = 100
    sims = 1000
    fixed_hits = 0
    best_hits = 0
    for _ in range(sims):
        a = [patient(rng) for _ in range(n)]
        b = [patient(rng) for _ in range(n)]
        pv = pvals(a, b)
        if pv['angio_reocclusion_30d'] < 0.05:
            fixed_hits += 1
        if min(pv.values()) < 0.05:
            best_hits += 1
    fixed_rate = fixed_hits / sims
    best_rate = best_hits / sims
    print('Null trial: identical 20%% 30-day reocclusion in both arms, n=%d/arm, %d sims' % (n, sims))
    print('Endpoints the unspecified spec allows: %d' % len(ENDPOINTS))
    print('False-positive rate, pre-specified single endpoint : %.3f' % fixed_rate)
    print('False-positive rate, best-of-%d endpoint choice     : %.3f' % (len(ENDPOINTS), best_rate))
    print('Inflation factor: %.1fx' % (best_rate / max(fixed_rate, 1e-9)))
    assert fixed_rate <= 0.07
    assert best_rate > 0.09 and best_rate > 1.5 * fixed_rate

    # Seed / replicate shopping on ONE fixed endpoint under the null
    first = None
    hits100 = 0
    for seed in range(1, 501):
        r = random.Random(seed)
        a = [patient(r) for _ in range(n)]
        b = [patient(r) for _ in range(n)]
        p = pvals(a, b)['angio_reocclusion_30d']
        if p < 0.05:
            if first is None:
                first = (seed, p)
            if seed <= 100:
                hits100 += 1
    print('Seed shopping on a null effect: first seed with p<0.05 = %s; %d of seeds 1-100 qualify' % (first, hits100))
    assert first is not None

    # Logical ambiguity of the criteria sentence: A=in-silico, B=lab, C=expert review
    print('\nCriteria ambiguity (A=in-silico, B=lab confirmation, C=expert review):')
    diff = 0
    for A, B, C in product([0, 1], repeat=3):
        r1 = (A and B) or C
        r2 = A and (B or C)
        if bool(r1) != bool(r2):
            diff += 1
            print('  A=%d B=%d C=%d -> reading1 ((A and B) or C)=%s, reading2 (A and (B or C))=%s' % (A, B, C, bool(r1), bool(r2)))
    print('Combinations where the two readings disagree: %d of 8' % diff)
    print('Under reading1, A=0,B=0,C=1 (no computation, no lab data, only an unrubricated review) passes.')
    assert diff == 2
    print('\nPROOF COMPLETE: no endpoint, effect size, power or pass rule is defined, so acceptance can be gamed.')

main()
