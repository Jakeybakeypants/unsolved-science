from fractions import Fraction as F

# Stdlib-only demonstration (no numpy needed).
# PHYS-20173 verification: tier1_formal + exact_numeric_verifier, criteria =
# 'Formal proof or exact algebraic/numeric verification with zero approximation'.
# The spec states NO target claim, so any true exact identity satisfies it.

def cmul(a, b):
    return (a[0]*b[0] - a[1]*b[1], a[0]*b[1] + a[1]*b[0])

def cadd(a, b):
    return (a[0]+b[0], a[1]+b[1])

def cconj(a):
    return (a[0], -a[1])

def cinv(a):
    n = a[0]*a[0] + a[1]*a[1]
    return (a[0]/n, -a[1]/n)

def matmul(A, B):
    n = len(A)
    R = [[(F(0), F(0)) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            s = (F(0), F(0))
            for k in range(n):
                s = cadd(s, cmul(A[i][k], B[k][j]))
            R[i][j] = s
    return R

def dagger(A):
    n = len(A)
    return [[cconj(A[j][i]) for j in range(n)] for i in range(n)]

def smatrix_2ch(K):
    # S = (1 + iK)(1 - iK)^-1 for real symmetric 2x2 K, exact rational arithmetic
    one = (F(1), F(0))
    zero = (F(0), F(0))
    P = [[(F(1) if i == j else F(0), K[i][j]) for j in range(2)] for i in range(2)]
    Q = [[(F(1) if i == j else F(0), -K[i][j]) for j in range(2)] for i in range(2)]
    det = cadd(cmul(Q[0][0], Q[1][1]), cmul((F(-1), F(0)), cmul(Q[0][1], Q[1][0])))
    di = cinv(det)
    Qi = [[cmul(Q[1][1], di), cmul((F(-1), F(0)), cmul(Q[0][1], di))],
          [cmul((F(-1), F(0)), cmul(Q[1][0], di)), cmul(Q[0][0], di)]]
    return matmul(P, Qi)

def unitarity_residual(K):
    S = smatrix_2ch(K)
    SS = matmul(S, dagger(S))
    res = F(0)
    for i in range(2):
        for j in range(2):
            target = F(1) if i == j else F(0)
            res += abs(SS[i][j][0] - target) + abs(SS[i][j][1])
    return res

def exact_verifier(name, residual_fn, cases):
    # Mimics 'exact algebraic/numeric verification with zero approximation'
    ok = all(residual_fn(c) == 0 for c in cases)
    print(f'  claim={name!r:62s} cases={len(cases):3d} ACCEPTED={ok}')
    return ok

# Case family 1: 'GOE-like' K-matrices (generic real symmetric rational)
goe_like = [[[F(a, 7), F(b, 5)], [F(b, 5), F(c, 3)]]
            for a in range(-4, 5) for b in range(-3, 4) for c in range(-2, 3)]
# Case family 2: deliberately NON-random-matrix structure (rank-one / diagonal / zero)
non_rmt = [[[F(0), F(0)], [F(0), F(0)]],
           [[F(5), F(0)], [F(0), F(-9, 2)]],
           [[F(1), F(1)], [F(1), F(1)]],
           [[F(10**6), F(3)], [F(3), F(-10**6)]]]

print('Exact-arithmetic (fractions.Fraction) verifier, zero approximation:')
a1 = exact_verifier('S S^dagger = 1 for S=(1+iK)/(1-iK), GOE-like K', unitarity_residual, goe_like)
a2 = exact_verifier('S S^dagger = 1 for NON-random-matrix K (diag/rank-1/zero)', unitarity_residual, non_rmt)

# Completely unrelated tautologies also satisfy the identical criteria
ids = [(F(a, 3), F(b, 7)) for a in range(-5, 6) for b in range(-5, 6)]
a3 = exact_verifier('(x+y)^2 - x^2 - 2xy - y^2 = 0 (no physics at all)',
                    lambda p: (p[0]+p[1])**2 - p[0]**2 - 2*p[0]*p[1] - p[1]**2, ids)
a4 = exact_verifier('0 == 0', lambda c: F(0), [None])

# Sanity: the check is not trivially always-true; a non-Hermitian K breaks it
bad_K = [[F(1), F(2)], [F(0), F(1)]]
bad_res = unitarity_residual(bad_K)
print(f'  control: non-symmetric K residual = {bad_res} (nonzero => check is a real test)')

print()
print('Result: tier1_formal/exact_numeric_verifier cannot distinguish the open')
print('RMT-for-nuclear-reactions problem from textbook identities: the spec has no')
print('target claim, ensemble, N->infinity limit, or observable (e.g. S-matrix')
print('correlation functions / Hauser-Feshbach limit). Passing exact checks above')
print('is independent of random-matrix statistics, and any of them satisfies the')
print('stated criteria.')
assert a1 and a2 and a3 and a4 and bad_res != 0
print('PROOF OK: vacuous acceptance demonstrated')
