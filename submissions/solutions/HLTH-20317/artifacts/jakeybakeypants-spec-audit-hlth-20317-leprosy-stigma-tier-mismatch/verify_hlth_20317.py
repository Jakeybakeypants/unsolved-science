import math
import random

# HLTH-20317 spec audit repro (stdlib only, deterministic, well under 5 s).
# Problem: cross-sectional survey of perceived stigma in leprosy-affected persons.
# Verification: tier3_hybrid_lab / protocol_peer_review, criteria 'in-silico screening then lab confirmation or expert review'.
# The spec fixes no instrument, cutoff, sample size, or adjustment set, so 'prevalence' and 'determinants' are unidentified.


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


# ---- Part 1: prevalence is arbitrary because the stigma cutoff is unspecified ----
rng = random.Random(20317)
N = 200
scores = []
for _ in range(N):
    p = rng.betavariate(2, 3)  # latent stigma propensity
    scores.append(sum(1 for _ in range(10) for _ in range(3) if rng.random() < p))  # 10 items scored 0-3, total 0-30

srt = sorted(scores)
mean = sum(scores) / N
median = srt[N // 2]
q3 = srt[int(0.75 * N)]
cutoffs = {
    'any item endorsed (>=1)': 1,
    'mean score': math.ceil(mean),
    'median score': median,
    'top quartile': q3,
    '>=2/3 of max (20)': 20,
    '>=5/6 of max (25)': 25,
}
print('Part 1: SAME 200 respondents, SAME scale, different cutoffs -> reported prevalence')
prev = {}
for name, c in cutoffs.items():
    k = sum(1 for s in scores if s >= c)
    prev[name] = k / N
    print('  %-26s cutoff=%2d  prevalence=%.3f' % (name, c, k / N))
spread = max(prev.values()) - min(prev.values())
print('  prevalence spread across defensible cutoffs = %.3f' % spread)
assert spread > 0.5

# ---- Part 2: 'determinants' sign flips with unspecified adjustment set (Simpson) ----
# stratum 1: grade-2 disability, stratum 2: no grade-2 disability
# tuple = (female stigma, female no-stigma, male stigma, male no-stigma)
strata = [(19, 1, 72, 8), (16, 64, 3, 17)]
A = sum(s[0] for s in strata)
B = sum(s[1] for s in strata)
C = sum(s[2] for s in strata)
D = sum(s[3] for s in strata)
crude = (A * D) / (B * C)
num = sum(a * d / (a + b + c + d) for a, b, c, d in strata)
den = sum(b * c / (a + b + c + d) for a, b, c, d in strata)
mh = num / den
print('Part 2: female-vs-male odds of perceived stigma, identical data')
print('  crude OR = %.3f (female protective)' % crude)
print('  disability-adjusted Mantel-Haenszel OR = %.3f (female risk factor)' % mh)
assert crude < 1 < mh

# ---- Part 3: no minimum sample size or precision requirement ----
for n in (20, 30, 400):
    lo, hi = wilson(n // 2, n)
    print('Part 3: n=%3d, observed 50%% -> 95%% Wilson CI [%.3f, %.3f], width %.3f' % (n, lo, hi, hi - lo))
lo30, hi30 = wilson(15, 30)
assert hi30 - lo30 > 0.3

print('LOOPHOLE CONFIRMED: prevalence and determinant claims are not identified by the spec, and the lab/in-silico tier cannot check them.')
