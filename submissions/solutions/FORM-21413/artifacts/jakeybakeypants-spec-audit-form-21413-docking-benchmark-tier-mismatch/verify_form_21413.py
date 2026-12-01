import math
from fractions import Fraction

# FORM-21413: DockBench / D3R GC2 self- and cross-docking (empirical pose-prediction benchmark)
# is catalogued as tier1_formal + exact_numeric_verifier ('zero approximation').
# Pure stdlib, deterministic, no randomness.

def rot(p):
    return (-p[0], -p[1], p[2])  # C2 rotation about z

def rmsd(ref, pred, perm):
    s = 0.0
    for i in range(len(pred)):
        for j in range(3):
            s += (ref[perm[i]][j] - pred[i][j]) ** 2
    return math.sqrt(s / len(pred))

# C2-symmetric 12-heavy-atom ligand (like many symmetric protease inhibitors)
crystal = [(1.5 * k, 0.6 * (-1) ** k, 0.0) for k in range(1, 7)]
crystal += [(-1.5 * k, -0.6 * (-1) ** k, 0.0) for k in range(1, 7)]
n = len(crystal)
ident = list(range(n))
swap = [(i + 6) % 12 for i in range(n)]

# Predicted pose = physically identical pose (same atom positions as a set), labels swapped by C2
pred = [rot(p) for p in crystal]
naive = rmsd(crystal, pred, ident)
sym = min(rmsd(crystal, pred, q) for q in (ident, swap))
THR = 2.0
print('--- 1. RMSD convention is unspecified ---')
print('naive index-matched RMSD of a perfect pose : %.3f A' % naive)
print('symmetry-corrected RMSD of same pose        : %.3f A' % sym)
nposes = 100
rate_naive = sum(1 for _ in range(nposes) if naive <= THR) / nposes
rate_sym = sum(1 for _ in range(nposes) if sym <= THR) / nposes
print('success rate @2A naive=%.2f  symmetry-corrected=%.2f' % (rate_naive, rate_sym))
assert naive > 10 and sym < 1e-12 and rate_naive == 0.0 and rate_sym == 1.0

# sanity: a truly wrong pose fails under both conventions
wrong = [(x + 6.0, y, z) for (x, y, z) in crystal]
wrong_sym = min(rmsd(crystal, wrong, q) for q in (ident, swap))
print('truly wrong pose (6 A shift) sym RMSD: %.3f A -> fails under both' % wrong_sym)
assert wrong_sym > THR

print('--- 2. self- vs cross-docking pooling is unspecified ---')
# 10 ligands x 10 receptors; diagonal = self-docking
self_ok, self_n = 9, 10
cross_ok, cross_n = 45, 90
full = (self_ok + cross_ok) / (self_n + cross_n)
print('self-only %.2f  cross-only %.2f  full matrix incl. diagonal %.2f' % (self_ok / self_n, cross_ok / cross_n, full))
lo = min(self_ok / self_n, cross_ok / cross_n)
hi = max(self_ok / self_n, cross_ok / cross_n)
for w in (0.0, 0.1, 0.5, 0.9, 1.0):
    print('  self weight %.1f -> pooled success %.3f' % (w, w * self_ok / self_n + (1 - w) * cross_ok / cross_n))
print('same predictions yield any headline number in [%.2f, %.2f]' % (lo, hi))
assert hi - lo >= 0.4 and lo < full < hi

print('--- 3. exact_numeric_verifier accepts tautologies ---')
# No dataset, receptor set, threshold, or target value is fixed by the spec, so a purely
# arithmetical identity satisfies 'exact numeric verification with zero approximation'.
taut = Fraction(1, 3) * 3 == 1 and Fraction(6, 5) ** 2 + Fraction(8, 5) ** 2 == 4
print('rational identity passes exact check, unrelated to docking:', taut)
assert taut
# RMSD thresholds are float computations; an exact Fraction test is not available for sqrt-based RMSD
d2 = Fraction(6, 5) ** 2 + Fraction(8, 5) ** 2
print('exact squared displacement = %s (rmsd exactly 2 -> boundary pose); float sqrt gives %r' % (d2, math.sqrt(float(d2))))
print('RESULT: spec is not a formal/exact problem; metric outcomes range 0%% to 100%% by convention alone.')
