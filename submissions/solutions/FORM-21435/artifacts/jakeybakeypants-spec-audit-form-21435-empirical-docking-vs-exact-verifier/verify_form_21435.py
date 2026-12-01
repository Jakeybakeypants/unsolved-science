import math
import random

random.seed(21435)

print('FORM-21435 spec audit: empirical docking paper vs tier1_formal exact_numeric_verifier')

# ---------------------------------------------------------------
# Part A: 'exact numeric verification with zero approximation' is ill-defined
# for the observables the source paper actually reports (pose RMSD, affinity
# ranks computed in floating point). The identical pose, summed in a different
# atom order, gives different bits under naive summation.
# ---------------------------------------------------------------
N_ATOMS = 40
ref = [[random.uniform(-10, 10) for _ in range(3)] for _ in range(N_ATOMS)]
pred = [[c + random.gauss(0, 0.7) for c in a] for a in ref]
sq = [sum((p - r) ** 2 for p, r in zip(pa, ra)) for pa, ra in zip(pred, ref)]

naive_vals = set()
fsum_vals = set()
idx = list(range(N_ATOMS))
for _ in range(300):
    random.shuffle(idx)
    s = 0.0
    for i in idx:
        s += sq[i]
    naive_vals.add(math.sqrt(s / N_ATOMS))
    fsum_vals.add(math.sqrt(math.fsum(sq[i] for i in idx) / N_ATOMS))

print('Part A: distinct RMSD bit-patterns for the SAME pose, 300 atom orderings')
print('  naive summation :', len(naive_vals))
print('  math.fsum       :', len(fsum_vals))
spread = max(naive_vals) - min(naive_vals)
print('  naive spread    : %.3e Angstrom' % spread)
assert len(naive_vals) > 1 and len(fsum_vals) == 1
print('  => a zero-tolerance equality check on RMSD depends on implementation details; no tolerance or arithmetic is specified.')

# ---------------------------------------------------------------
# Part B: No target / hidden set / metric is specified, so a verifier that
# checks 'exact numeric match' can only compare against a stored reference.
# Echoing the published/reference values passes with zero predictive content.
# ---------------------------------------------------------------
def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0] * len(v)
    for k, i in enumerate(order):
        r[i] = k
    return r

def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    n = len(a)
    d2 = sum((x - y) ** 2 for x, y in zip(ra, rb))
    return 1 - 6 * d2 / (n * (n * n - 1))

n = 10  # small ligand set, as in a typical per-series affinity ranking
true_aff = [random.uniform(-12, -5) for _ in range(n)]
echo = list(true_aff)
print('Part B: echo of reference values -> exact match, Spearman = %.3f' % spearman(echo, true_aff))
assert echo == true_aff

# ---------------------------------------------------------------
# Part C: fixed-seed / best-of-N overfitting. With no held-out blind set and no
# cap on submission attempts, random rankings reach a high Spearman by chance.
# ---------------------------------------------------------------
TRIALS = 20000
best = -2.0
sum_rho = 0.0
for _ in range(TRIALS):
    guess = [random.random() for _ in range(n)]
    rho = spearman(guess, true_aff)
    sum_rho += rho
    if rho > best:
        best = rho
print('Part C: %d random (zero-skill) rankings of %d ligands' % (TRIALS, n))
print('  mean Spearman = %.3f, best Spearman = %.3f' % (sum_rho / TRIALS, best))
assert abs(sum_rho / TRIALS) < 0.05 and best > 0.8
print('  => cherry-picked chance ranking looks like a skilled docking/metadynamics result.')

print('RESULT: FORM-21435 is an empirical computational-chemistry paper (FXR ligand pose/affinity prediction) filed under tier1_formal / exact_numeric_verifier with no concrete formal statement; criteria are unsatisfiable or trivially gameable.')
