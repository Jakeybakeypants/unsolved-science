import math
from fractions import Fraction

# FORM-20241: tractability of multivariate integration is an ASYMPTOTIC property
# (behaviour as d -> infinity and eps -> 0). The paired verifier is
# 'exact_numeric_verifier' (zero approximation), which can only check finitely many (d, eps).
# Exact initial error^2 for anchored weighted Sobolev space: prod_j (1 + gamma_j/3).

N = 1000

def w_true(j):
    return Fraction(1, j * j)

def w_cheat(j):
    return Fraction(1, j * j) if j <= N else Fraction(1)

def exact_prod(w, d):
    p = Fraction(1)
    for j in range(1, d + 1):
        p *= 1 + w(j) / 3
    return p

def log_prod(w, d):
    s = 0.0
    for j in range(1, d + 1):
        s += math.log1p(float(w(j)) / 3.0)
    return s

# 1) Exact rational agreement on every checkable dimension (finite exact check passes for both)
ok = True
for d in (1, 5, 20, 60):
    if exact_prod(w_true, d) != exact_prod(w_cheat, d):
        ok = False
print('exact rational equality for d<=60 (identical on all finitely checked cases):', ok)

# 2) Asymptotic behaviour differs completely (logs only, no overflow)
for d in (N, 10 * N, 100 * N):
    lt = log_prod(w_true, d)
    lc = log_prod(w_cheat, d)
    print('d=%d: log e0^2 true=%.6f  cheat=%.3f' % (d, lt, lc))

sum_true = sum(1.0 / (j * j) for j in range(1, 100 * N + 1))
sum_cheat = sum(float(w_cheat(j)) for j in range(1, 100 * N + 1))
print('sum gamma_j (d=1e5): true=%.4f (converges, strong tractability)  cheat=%.1f (diverges linearly)' % (sum_true, sum_cheat))

assert ok
assert log_prod(w_true, 100 * N) < 0.6
assert log_prod(w_cheat, 100 * N) > 1000
print('PROOF: a finite exact check cannot distinguish tractable from intractable weight sequences; verifier certifies nothing about tractability.')
