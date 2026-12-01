import math
import random
from fractions import Fraction

# FORM-21493: D3R Grand Challenge 4 ensemble docking benchmark.
# Listed as tier1_formal / exact_numeric_verifier / 'zero approximation'.
# The underlying science is empirical: pose RMSD and affinity-ranking metrics.
# Stdlib only.

print('=== A1: float RMSD is not bitwise reproducible (atom/summation order) ===')
rng = random.Random(1)
n_atoms = 40
ref = [[rng.uniform(-10, 10) for _ in range(3)] for _ in range(n_atoms)]
pose = [[c + rng.gauss(0, 0.7) for c in a] for a in ref]
d2 = [sum((x - y) ** 2 for x, y in zip(a, b)) for a, b in zip(ref, pose)]
vals = set()
for _ in range(300):
    idx = list(range(n_atoms))
    rng.shuffle(idx)
    s = 0.0
    for i in idx:
        s += d2[i]
    vals.add(math.sqrt(s / n_atoms))
print('distinct bitwise RMSD values for the SAME pose, 300 atom orderings:', len(vals))
print('spread:', max(vals) - min(vals))
A1 = len(vals) > 1

print('=== A2: exact RMSD is almost never rational, so zero-approximation equality is ill-defined ===')
rng2 = random.Random(2)
rational = 0
trials = 2000
for _ in range(trials):
    n = 30
    tot = 0
    for _ in range(n):
        for _ in range(3):
            d = rng2.randint(0, 9) - rng2.randint(0, 9)
            tot += d * d
    f = Fraction(tot, n)
    p, q = f.numerator, f.denominator
    if math.isqrt(p) ** 2 == p and math.isqrt(q) ** 2 == q:
        rational += 1
print('integer-grid poses with exactly rational RMSD: %d / %d' % (rational, trials))
A2 = rational < trials * 0.05

print('=== B: reference-leaking oracle ensemble selection ===')
rng3 = random.Random(3)
n_lig, k = 20, 50
honest = 0
oracle = 0
for _ in range(n_lig):
    rm = [math.exp(rng3.gauss(math.log(5.0), 0.5)) for _ in range(k)]
    honest += rm[0] < 2.0
    oracle += min(rm) < 2.0
print('success (<2 A) honest top-1 (no reference): %d/%d' % (honest, n_lig))
print('success (<2 A) best-of-%d chosen using crystal reference: %d/%d' % (k, oracle, n_lig))
B = oracle > honest + 8

print('=== C: best-of-N ranking search on a tiny affinity set ===')
rng4 = random.Random(4)
n = 20
pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]

def tau(p, t):
    c = 0
    for i, j in pairs:
        c += 1 if (p[i] - p[j]) * (t[i] - t[j]) > 0 else -1
    return c / len(pairs)

truth = [rng4.random() for _ in range(n)]
best_t, best_p = -2.0, None
for _ in range(5000):
    p = [rng4.random() for _ in range(n)]
    tt = tau(p, truth)
    if tt > best_t:
        best_t, best_p = tt, p
fresh = [tau(best_p, [rng4.random() for _ in range(n)]) for _ in range(200)]
mean_fresh = sum(fresh) / len(fresh)
print('Kendall tau of best random ranking on scored set (n=20): %.3f' % best_t)
print('same ranking on 200 fresh truth sets, mean tau: %.3f' % mean_fresh)
C = best_t > 0.45 and abs(mean_fresh) < 0.1

print('RESULT A1=%s A2=%s B=%s C=%s' % (A1, A2, B, C))
assert A1 and A2 and B and C
print('PROOF OK: exact/zero-approximation verification does not fit this empirical docking benchmark, and the metrics can be gamed.')
