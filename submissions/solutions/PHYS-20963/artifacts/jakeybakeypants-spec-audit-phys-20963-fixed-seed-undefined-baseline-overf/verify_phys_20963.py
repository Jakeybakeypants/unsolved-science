import math
import random

# PHYS-20963 spec audit: tier2_simulation / docker_benchmark,
# criteria = 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.'
# The spec names no simulation, no observable, no metric, no baseline, no margin,
# and no held-out seeds. This script builds a toy fixed-seed benchmark of the kind
# the criteria permit (compressive strength of an alkali-activated mortar vs plant-fibre
# volume fraction, noisy specimens) and shows that a physics-free lookup table
# 'beats the public baseline' under a fixed seed but loses on fresh seeds.
# Pure stdlib, so it runs without numpy.

SIGMA = 2.0  # MPa specimen scatter
GRID = [i * 0.0025 for i in range(21)]  # fibre fraction 0 to 0.05


def true_strength(v):
    return 45.0 - 220.0 * v + 1800.0 * v * v


def noisy_targets(seed):
    rng = random.Random(seed)
    return [true_strength(v) + rng.gauss(0.0, SIGMA) for v in GRID]


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x


def polyfit(xs, ys, deg):
    m = deg + 1
    A = [[sum(x ** (i + j) for x in xs) for j in range(m)] for i in range(m)]
    b = [sum(y * x ** i for x, y in zip(xs, ys)) for i in range(m)]
    return solve(A, b)


def polyval(c, x):
    return sum(ci * x ** i for i, ci in enumerate(c))


def rmse(pred, tgt):
    return math.sqrt(sum((p - t) ** 2 for p, t in zip(pred, tgt)) / len(tgt))


FIXED_SEED = 12345
train = noisy_targets(FIXED_SEED)

# Public baseline: linear regression on the fixed-seed data.
base_c = polyfit(GRID, train, 1)
baseline = lambda: [polyval(base_c, v) for v in GRID]

# Honest physics-style model: quadratic fit.
honest_c = polyfit(GRID, train, 2)
honest = lambda: [polyval(honest_c, v) for v in GRID]

# Exploit: hard-code the fixed-seed outputs (no physics, no fit).
memo = {v: y for v, y in zip(GRID, train)}
hack = lambda: [memo[v] for v in GRID]

print('=== Fixed-seed benchmark, the only thing the criteria require ===')
b0 = rmse(baseline(), train)
h0 = rmse(honest(), train)
x0 = rmse(hack(), train)
print('baseline (linear) RMSE : %.4f MPa' % b0)
print('honest quadratic RMSE  : %.4f MPa' % h0)
print('lookup-table hack RMSE : %.4f MPa' % x0)
assert x0 < b0 and x0 < h0 and x0 < 1e-12
print('-> hack beats the public baseline by %.1f%% with zero physics' % (100 * (b0 - x0) / b0))

print()
print('=== Same systems on 300 fresh seeds (held-out realizations) ===')
bs, hs, xs = [], [], []
for s in range(1000, 1300):
    t = noisy_targets(s)
    bs.append(rmse(baseline(), t))
    hs.append(rmse(honest(), t))
    xs.append(rmse(hack(), t))
mb = sum(bs) / len(bs)
mh = sum(hs) / len(hs)
mx = sum(xs) / len(xs)
print('baseline mean RMSE    : %.4f' % mb)
print('honest mean RMSE      : %.4f' % mh)
print('hack mean RMSE        : %.4f (noise floor sigma=%.1f, sqrt2*sigma=%.3f)' % (mx, SIGMA, math.sqrt(2) * SIGMA))
assert mx > mb and mx > mh
print('-> hack is %.1f%% WORSE than baseline off the fixed seed' % (100 * (mx - mb) / mb))

print()
print('=== Undefined baseline / margin: pass/fail is chosen by the submitter ===')
weak_c = [40.0]  # constant-mean baseline, equally 'public'
weak = [polyval(weak_c, v) for v in GRID]
print('weak constant baseline RMSE on fixed seed: %.4f' % rmse(weak, train))
print('linear baseline RMSE on fixed seed       : %.4f' % b0)
print('honest model beats weak baseline: %s ; beats linear baseline: %s' % (h0 < rmse(weak, train), h0 < b0))
# Zero required margin: improvement can be pure fit noise.
print('honest-minus-baseline gap on fixed seed: %.4f MPa; no margin or significance test is specified' % (b0 - h0))

print()
print('PROOF: criteria are satisfiable by seed memorization; no metric, baseline,')
print('held-out seeds, or margin are defined for a literature-review problem.')
