import math
import random

# PHYS-20635 spec audit repro (stdlib only).
# The spec says: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.'  It defines no simulator, metric,
# baseline, held-out seeds, or identifiability requirement.  This script shows
# two concrete exploits on a toy stage-structured habitat->productivity model.

T = 60
BETA = 2.0
SIGMA = 1.0
FIXED_SEED = 12345

h1 = [math.sin(2 * math.pi * t / 12.0) + 0.5 * math.cos(2 * math.pi * t / 5.0) for t in range(T)]


def make_series(seed):
    rng = random.Random(seed)
    return [BETA * h1[t] + rng.gauss(0.0, SIGMA) for t in range(T)]


def rmse(pred, y):
    return math.sqrt(sum((p - q) ** 2 for p, q in zip(pred, y)) / len(y))


# ---------- Exploit 1: fixed-seed memorisation beats the baseline and the true model ----------
y_fixed = make_series(FIXED_SEED)
mean_y = sum(y_fixed) / T
baseline_pred = [mean_y] * T                      # a plausible 'public baseline'
true_model_pred = [BETA * h for h in h1]          # the data-generating mechanism
cheater_pred = list(y_fixed)                      # replays the fixed-seed noise realisation

print('=== Exploit 1: fixed-seed benchmark ===')
r_base = rmse(baseline_pred, y_fixed)
r_true = rmse(true_model_pred, y_fixed)
r_cheat = rmse(cheater_pred, y_fixed)
print('fixed seed RMSE  baseline=%.4f  true_mechanism=%.4f  memoriser=%.6f' % (r_base, r_true, r_cheat))
assert r_cheat < r_base and r_cheat < r_true
print('memoriser objectively beats baseline AND the true mechanism on the fixed seed')

# Fresh seeds: the same memoriser is worse than the true model and carries no mechanism.
n = 200
sb = st = sc = 0.0
for s in range(1, n + 1):
    y = make_series(10000 + s)
    sb += rmse(baseline_pred, y)
    st += rmse(true_model_pred, y)
    sc += rmse(cheater_pred, y)
sb /= n
st /= n
sc /= n
print('fresh seeds (n=%d) mean RMSE  baseline=%.4f  true_mechanism=%.4f  memoriser=%.4f' % (n, sb, st, sc))
assert sc > st * 1.2
print('memoriser degrades by factor %.2f relative to the true model off-seed' % (sc / st))

# ---------- Exploit 2: unidentifiable mechanistic associations among habitat variables ----------
# Two habitat variables (juvenile-stage and adult-stage) that are collinear, as is
# common for associated habitat variables; the title asks for 'mechanistic associations'.
h2 = [2.0 * v for v in h1]


def prod(a1, a2):
    return [a1 * x + a2 * z for x, z in zip(h1, h2)]


A = prod(2.0, 0.0)   # all effect via variable 1
B = prod(0.0, 1.0)   # all effect via variable 2
C = prod(1.0, 0.5)   # split between the two
max_diff = max(max(abs(p - q) for p, q in zip(A, B)), max(abs(p - q) for p, q in zip(A, C)))
g11 = sum(x * x for x in h1)
g12 = sum(x * z for x, z in zip(h1, h2))
g22 = sum(z * z for z in h2)
det = g11 * g22 - g12 * g12
print('\n=== Exploit 2: identifiability ===')
print('Gram determinant = %.3e (rank-deficient)' % det)
print('max |prediction difference| between mechanistically different parameter sets = %.3e' % max_diff)
assert abs(det) < 1e-6 and max_diff < 1e-9
print('Three contradictory stage/driver attributions give identical productivity output;')
print('any output-only score cannot tell which habitat driver is responsible.')
print('\nPROOF COMPLETE: spec is gameable (seed replay) and mechanistically unidentifiable.')
