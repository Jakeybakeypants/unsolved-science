from fractions import Fraction as F
import math

# PHYS-20086 audit. Stdlib only (fractions, math).
# Spec: tier1_formal / exact_numeric_verifier, criteria = 'exact algebraic/numeric
# verification with zero approximation'. Source paper: HDG overview + open problems
# (asymptotic error analysis of a PDE discretisation in d>=2).
# Demonstration: a 1D exact-rational P1 solve of -u''=f (a degenerate stand-in for HDG)
# passes an exact zero-error check on one observable (nodal error) and fails it on
# another (midpoint error), so the pass/fail verdict depends on which observable
# the unspecified verifier checks. A vacuous exact identity also satisfies the criteria.

def u_ex(x):
    return x**3 - x**4          # u(0)=u(1)=0, -u'' = 12x^2 - 6x

F_COEF = {2: F(12), 1: F(-6)}   # f(x) = 12 x^2 - 6 x

def hat_integrals(m, a, b):
    h = b - a
    s1 = (b**(m + 1) - a**(m + 1)) / (m + 1)
    s2 = (b**(m + 2) - a**(m + 2)) / (m + 2)
    rising = (s2 - a * s1) / h      # int x^m (x-a)/h
    falling = (b * s1 - s2) / h     # int x^m (b-x)/h
    return rising, falling

def solve(n):
    # nonuniform mesh, exact rationals
    x = [F(i * (i + 1), n * (n + 1)) for i in range(n + 1)]
    h = [x[i + 1] - x[i] for i in range(n)]
    N = n - 1
    diag = [1 / h[i - 1] + 1 / h[i] for i in range(1, n)]
    off = [-1 / h[i] for i in range(1, n - 1)]
    b = []
    for i in range(1, n):
        val = F(0)
        for m, c in F_COEF.items():
            r, _ = hat_integrals(m, x[i - 1], x[i])
            _, fl = hat_integrals(m, x[i], x[i + 1])
            val += c * (r + fl)
        b.append(val)
    # Thomas algorithm in exact arithmetic
    cp = [F(0)] * N
    dp = [F(0)] * N
    cp[0] = off[0] / diag[0] if N > 1 else F(0)
    dp[0] = b[0] / diag[0]
    for i in range(1, N):
        den = diag[i] - off[i - 1] * cp[i - 1]
        if i < N - 1:
            cp[i] = off[i] / den
        dp[i] = (b[i] - off[i - 1] * dp[i - 1]) / den
    U = [F(0)] * N
    U[-1] = dp[-1]
    for i in range(N - 2, -1, -1):
        U[i] = dp[i] - cp[i] * U[i + 1]
    return x, [F(0)] + U + [F(0)]

def errors(n):
    x, U = solve(n)
    nodal = max(abs(u_ex(x[i]) - U[i]) for i in range(n + 1))
    mid = max(abs(u_ex((x[i] + x[i + 1]) / 2) - (U[i] + U[i + 1]) / 2) for i in range(n))
    return nodal, mid

def vacuous_exact_verifier(claim_fn):
    # Literal reading of the criteria: exact rational check, zero approximation.
    return bool(claim_fn())

print('--- Exact-rational P1 solve of -u\'\'=f on nonuniform meshes ---')
prev = None
rows = []
for n in (4, 8, 16, 32):
    nodal, mid = errors(n)
    rows.append((n, nodal, mid))
    rate = '' if prev is None else ' rate=%.3f' % math.log2(float(prev) / float(mid))
    print('n=%2d nodal_err=%s (exact Fraction)  midpoint_err=%.3e%s' % (n, nodal, float(mid), rate))
    prev = mid

all_nodal_zero = all(r[1] == 0 for r in rows)
all_mid_nonzero = all(r[2] != 0 for r in rows)
print('Nodal error EXACTLY zero on every mesh:', all_nodal_zero)
print('Midpoint error nonzero on every mesh   :', all_mid_nonzero)
print('=> same discretisation PASSES or FAILS an exact zero-approximation check depending')
print('   on the unspecified observable; nodal exactness is a 1D artefact, not an HDG property.')

triv = vacuous_exact_verifier(lambda: F(1, 3) * 3 == 1 and F(1, 10) + F(2, 10) == F(3, 10))
print('Vacuous exact identity accepted by literal criteria:', triv)
print('Float check of the same identity (0.1+0.2==0.3):', 0.1 + 0.2 == 0.3)

assert all_nodal_zero and all_mid_nonzero and triv
print('PROOF COMPLETE: criteria do not fix a target theorem, observable, norm, dimension or mesh family;')
print('exact-zero checks are either trivially satisfiable or observable-dependent, while the source')
print('result is an asymptotic (h->0) convergence statement that no finite exact check can certify.')
