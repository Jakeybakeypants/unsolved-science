import math
import random

# Stdlib-only demonstration (no numpy needed).
# HLTH-20591 gives no concrete problem, no anemia/iron-deficiency definition, no endpoint, no population,
# and the verifier is a generic 'protocol_peer_review' template (verifier_repo is 'pending').


def pval(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    pp = (x1 + x2) / (n1 + n2)
    if pp <= 0.0 or pp >= 1.0:
        return 1.0
    se = math.sqrt(pp * (1 - pp) * (1.0 / n1 + 1.0 / n2))
    z = (p1 - p2) / se
    return math.erfc(abs(z) / math.sqrt(2))


# ---- Part 1: 'anemia' / 'iron deficiency' prevalence depends on unstated definition ----
rng = random.Random(20591)
N = 20000
cohort = []
for _ in range(N):
    male = rng.random() < 0.55
    hb = rng.gauss(11.6 if male else 10.9, 1.5)
    ferritin = math.exp(rng.gauss(math.log(40), 1.0))  # ug/L, lognormal
    cohort.append((male, hb, ferritin))


def prev(fn):
    return sum(1 for c in cohort if fn(c)) / N


anemia_defs = {
    'WHO sex-specific (M<13, F<12)': lambda c: c[1] < (13.0 if c[0] else 12.0),
    'uniform Hb<12': lambda c: c[1] < 12.0,
    'uniform Hb<11': lambda c: c[1] < 11.0,
    'uniform Hb<10': lambda c: c[1] < 10.0,
}
id_defs = {
    'ferritin<15': lambda c: c[2] < 15,
    'ferritin<30': lambda c: c[2] < 30,
    'ferritin<45': lambda c: c[2] < 45,
    'ferritin<100 (inflammation)': lambda c: c[2] < 100,
}
print('Same simulated GI-bleed cohort, different unstated definitions:')
ap = []
for k, f in anemia_defs.items():
    v = prev(f)
    ap.append(v)
    print('  anemia  %-32s prevalence=%.3f' % (k, v))
ip = []
for k, f in id_defs.items():
    v = prev(f)
    ip.append(v)
    print('  iron-def %-31s prevalence=%.3f' % (k, v))
anemia_range = max(ap) - min(ap)
id_range = max(ip) - min(ip)
print('  anemia prevalence spread = %.3f ; iron-deficiency spread = %.3f' % (anemia_range, id_range))

# ---- Part 2: endpoint switching on a TRUE NULL treatment (no effect at all) ----
# 3 timepoints x 3 responder thresholds = 9 admissible endpoints, none fixed by the spec.
rng = random.Random(7)
TRIALS = 1500
n = 60
thresholds = [1.0, 1.5, 2.0]


def arm():
    counts = [0] * 9
    for _ in range(n):
        d = 0.0
        for t in range(3):
            d += rng.gauss(0.5, 0.8)  # cumulative Hb change, identical in both arms
            for j, th in enumerate(thresholds):
                if d >= th:
                    counts[t * 3 + j] += 1
    return counts


fp_fixed = 0
fp_any = 0
for _ in range(TRIALS):
    a = arm()
    b = arm()
    ps = [pval(a[i], n, b[i], n) for i in range(9)]
    if ps[4] < 0.05:  # one prespecified endpoint (week 8, >=1.5 g/dL)
        fp_fixed += 1
    if min(ps) < 0.05:  # best-of-9 reporting, which the spec does not forbid
        fp_any += 1

r_fixed = fp_fixed / TRIALS
r_any = fp_any / TRIALS
print()
print('Null-effect iron-therapy trials (n=%d/arm, %d sims):' % (n, TRIALS))
print('  false-positive rate, ONE prespecified endpoint : %.3f' % r_fixed)
print('  false-positive rate, best of 9 endpoints       : %.3f' % r_any)

assert anemia_range > 0.25, anemia_range
assert id_range > 0.3, id_range
assert r_any > 2.5 * r_fixed and r_any > 0.15, (r_fixed, r_any)
print()
print('PROOF: unspecified definitions/endpoints change prevalence by >25 percentage points and inflate')
print('null false-positive rate several-fold; criteria give no way to reject this.')
