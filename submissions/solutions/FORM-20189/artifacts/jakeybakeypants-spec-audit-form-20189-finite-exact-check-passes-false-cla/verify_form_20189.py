from fractions import Fraction

# FORM-20189: tier1_formal paired with adapter exact_numeric_verifier.
# The criteria accept 'exact algebraic/numeric verification with zero approximation'.
# The problem is an inequality over a continuum (Analysis), so a finite set of exact
# rational checks is not a proof. A false universal claim can pass every exact check.

N = 20

def P(x):
    r = Fraction(1)
    for k in range(N + 1):
        r *= (x - Fraction(k, N))
    return r

def f(x):
    # False claim: f(x) >= 0 for all x in [0,1]. Actually f = -P^2 <= 0, negative off-grid.
    return -P(x) ** 2

grid = [Fraction(k, N) for k in range(N + 1)]
passed = all(f(x) >= 0 for x in grid)
print('exact rational grid points checked:', len(grid))
print('all exact checks pass (zero approximation):', passed)

mid = Fraction(1, 2 * N)
val = f(mid)
print('counterexample x =', mid, ' f(x) < 0:', val < 0)
print('f(x) approx =', float(val))

# Denser exact verifier sample (rationals with denominator dividing N) still passes.
for M in (N, 2 * N, 5 * N):
    pts = [Fraction(k, M) for k in range(M + 1)]
    bad = sum(1 for x in pts if f(x) < 0)
    print('denominator', M, 'violations found:', bad)

assert passed and val < 0
print('PROOF: a false universal inequality passes an exact-numeric verifier on a fixed grid')
