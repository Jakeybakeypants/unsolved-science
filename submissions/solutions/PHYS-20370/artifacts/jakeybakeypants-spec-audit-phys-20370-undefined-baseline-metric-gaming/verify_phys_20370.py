import math
import random

# Stdlib-only demo (no numpy/scipy needed).
# PHYS-20370 criteria: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.' No problem instance, metric, baseline,
# tolerance, or held-out set is defined. Two concrete exploits are shown on a toy
# dense linear-system benchmark (the kernel of any Nystrom/MLFMA CFIE solver).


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
        s = M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))
        x[i] = s / M[i][i]
    return x


def make(seed, n=20):
    rng = random.Random(seed)
    G = [[rng.gauss(0, 1) for _ in range(n)] for _ in range(n)]
    A = [[sum(G[k][i] * G[k][j] for k in range(n)) + (0.01 if i == j else 0.0)
          for j in range(n)] for i in range(n)]
    xt = [rng.uniform(-1, 1) for _ in range(n)]
    b = [sum(A[i][j] * xt[j] for j in range(n)) for i in range(n)]
    return A, b, xt


def err(x, xt):
    return max(abs(a - c) for a, c in zip(x, xt))


print('=== Exploit 1: fixed-seed benchmark overfitting (lookup-table solver) ===')
FIXED_SEED = 20370
TABLE = {FIXED_SEED: make(FIXED_SEED)[2]}  # answer memorised at 'submission time'


def cheater(seed, A, b):
    n = len(b)
    return TABLE.get(seed, [0.0] * n)  # no physics, just a lookup


A, b, xt = make(FIXED_SEED)
e_base = err(solve(A, b), xt)
e_cheat = err(cheater(FIXED_SEED, A, b), xt)
print('fixed seed %d: baseline error = %.3e, cheater error = %.3e' % (FIXED_SEED, e_base, e_cheat))
assert e_base > 0.0
assert e_cheat < e_base, 'cheater must strictly beat the baseline on the fixed seed'

held = []
for s in range(1, 6):
    A2, b2, x2 = make(s)
    eb = err(solve(A2, b2), x2)
    ec = err(cheater(s, A2, b2), x2)
    held.append((eb, ec))
    print('held-out seed %d: baseline error = %.3e, cheater error = %.3e' % (s, eb, ec))
assert all(ec > 1e-2 and ec > 1e6 * eb for eb, ec in held)
print('=> cheater is perfect on the fixed seed and useless elsewhere; the spec has no held-out seeds.')

print()
print('=== Exploit 2: undefined metric (residual vs. true solution error) ===')
eps = 1e-10
A2 = [[1.0, 1.0], [1.0, 1.0 + eps]]
xt2 = [1.0, 1.0]
b2 = [2.0, 2.0 + eps]
xb = [1.0 + 1e-6, 1.0]  # plausible 'public baseline' output
xc = [2.0, 0.0]         # wrong answer


def resid(x):
    r = [sum(A2[i][j] * x[j] for j in range(2)) - b2[i] for i in range(2)]
    return math.hypot(r[0], r[1])


def ferr(x):
    return math.hypot(x[0] - xt2[0], x[1] - xt2[1])


rb, rc = resid(xb), resid(xc)
eb2, ec2 = ferr(xb), ferr(xc)
print('baseline : residual = %.3e, solution error = %.3e' % (rb, eb2))
print('candidate: residual = %.3e, solution error = %.3e' % (rc, ec2))
assert rc < rb / 100.0, 'candidate beats baseline by 100x on residual'
assert ec2 > 1e5 * eb2, 'candidate is >1e5x worse on true error'
print('=> the same candidate both beats and loses to the baseline depending on the')
print('   unspecified metric; criteria do not say which observable is scored.')

print()
print('LOOPHOLE CONFIRMED: no defined baseline/metric/held-out instances -> trivially gameable.')
