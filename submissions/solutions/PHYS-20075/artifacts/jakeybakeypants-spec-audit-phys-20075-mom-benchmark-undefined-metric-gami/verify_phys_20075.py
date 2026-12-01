import math
import random

# Pure-stdlib repro (no numpy needed). Ill-conditioned dense SPD system used as a
# stand-in for a first-kind MoM impedance matrix Z I = V. PHYS-20075's criteria say only:
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the
# public baseline.' No geometry, operator, metric, baseline, or hold-out seeds are defined.

N = 8


def hilbert(n):
    return [[1.0 / (i + j + 1) for j in range(n)] for i in range(n)]


def matvec(A, x):
    return [sum(a * b for a, b in zip(row, x)) for row in A]


def norm2(v):
    return math.sqrt(sum(t * t for t in v))


def solve(A, b):
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))
        x[i] = s / M[i][i]
    return x


def norm1(A):
    n = len(A)
    return max(sum(abs(A[i][j]) for i in range(n)) for j in range(n))


def cond1(A):
    n = len(A)
    cols = []
    for j in range(n):
        e = [0.0] * n
        e[j] = 1.0
        cols.append(solve(A, e))
    inv = [[cols[j][i] for j in range(n)] for i in range(n)]
    return norm1(A) * norm1(inv)


def rel_err(x, xt):
    return norm2([a - b for a, b in zip(x, xt)]) / norm2(xt)


def rel_res(A, x, b):
    r = [a - c for a, c in zip(matvec(A, x), b)]
    return norm2(r) / norm2(b)


A = hilbert(N)
rng = random.Random(2013)
x_true = [0.5 + rng.random() for _ in range(N)]
b = matvec(A, x_true)

# Public 'baseline': plain pivoted Gaussian elimination
x_base = solve(A, b)
cond_base = cond1(A)
print('BASELINE cond1=%.3e rel_err=%.3e rel_res=%.3e' % (cond_base, rel_err(x_base, x_true), rel_res(A, x_base, b)))

# EXPLOIT 1: condition number is not a fidelity metric. Replace the operator by its
# diagonal ('formulation' with excellent conditioning) and solve that instead.
A_fake = [[A[i][j] if i == j else 0.0 for j in range(N)] for i in range(N)]
x_fake = solve(A_fake, b)
cond_fake = cond1(A_fake)
err_fake = rel_err(x_fake, x_true)
print('EXPLOIT1 diag-only operator: cond1=%.3e (baseline/fake = %.1e x better) but rel_err vs true physics=%.3e' % (cond_fake, cond_base / cond_fake, err_fake))
assert cond_fake < cond_base * 1e-6
assert err_fake > 0.1

# EXPLOIT 2: residual is not error. Add the smallest-eigenvalue eigenvector (found by
# inverse iteration) to the true solution: residual is tiny, error is O(1).
v = [1.0] * N
for _ in range(5):
    v = solve(A, v)
    nv = norm2(v)
    v = [t / nv for t in v]
x_bad = [a + c for a, c in zip(x_true, v)]
err_bad = rel_err(x_bad, x_true)
res_bad = rel_res(A, x_bad, b)
print('EXPLOIT2 near-nullspace answer: rel_res=%.3e (passes a 1e-8 residual gate) but rel_err=%.3e' % (res_bad, err_bad))
assert res_bad < 1e-8
assert err_bad > 0.1

# EXPLOIT 3: fixed-seed overfitting. A 'solver' memorizes the single published seed.
memo = {tuple(b): list(x_true)}


def cheater(bvec):
    return memo.get(tuple(bvec), [0.0] * N)


print('EXPLOIT3 fixed-seed lookup: fixed-seed rel_err=%.3e (beats baseline %.3e)' % (rel_err(cheater(b), x_true), rel_err(x_base, x_true)))
assert rel_err(cheater(b), x_true) == 0.0
fails = 0
for s in range(1, 6):
    r2 = random.Random(s)
    xt2 = [0.5 + r2.random() for _ in range(N)]
    b2 = matvec(A, xt2)
    e = rel_err(cheater(b2), xt2)
    fails += e > 0.99
    print('  held-out seed %d: lookup rel_err=%.3f, baseline rel_err=%.3e' % (s, e, rel_err(solve(A, b2), xt2)))
assert fails == 5

print('PROOF: the same spec admits winners under condition number, residual, or fixed-seed error that are physically wrong or non-generalizing.')
