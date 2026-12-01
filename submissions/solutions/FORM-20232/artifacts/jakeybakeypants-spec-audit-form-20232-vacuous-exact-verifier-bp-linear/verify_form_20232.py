from fractions import Fraction as F


def exact_inverse(A):
    n = len(A)
    M = [row[:] + [F(int(i == j)) for j in range(n)] for i, row in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [row[n:] for row in M]


def gabp(A, b, iters=300):
    n = len(A)
    P = {(i, j): 0.0 for i in range(n) for j in range(n) if i != j}
    m = dict(P)
    for _ in range(iters):
        nP, nm = {}, {}
        for (i, j) in P:
            Pi = A[i][i] + sum(P[(k, i)] for k in range(n) if k not in (i, j))
            hi = b[i] + sum(m[(k, i)] for k in range(n) if k not in (i, j))
            nP[(i, j)] = -A[i][j] ** 2 / Pi
            nm[(i, j)] = -A[i][j] * hi / Pi
        P, m = nP, nm
    means, variances = [], []
    for i in range(n):
        Pi = A[i][i] + sum(P[(k, i)] for k in range(n) if k != i)
        hi = b[i] + sum(m[(k, i)] for k in range(n) if k != i)
        means.append(hi / Pi)
        variances.append(1.0 / Pi)
    return means, variances


FA = [[F(1), F(3, 10), F(3, 10)], [F(3, 10), F(1), F(3, 10)], [F(3, 10), F(3, 10), F(1)]]
fb = [F(1), F(2), F(3)]
Inv = exact_inverse(FA)
ex_mean = [sum(Inv[i][j] * fb[j] for j in range(3)) for i in range(3)]
ex_var = [Inv[i][i] for i in range(3)]
A = [[float(x) for x in r] for r in FA]
b = [float(x) for x in fb]
mu, var = gabp(A, b)
print('Loopy 3-cycle linear (Gaussian) BP vs exact inference')
for i in range(3):
    print(i, 'mean err=%.3e' % abs(mu[i] - float(ex_mean[i])),
          'var BP=%.6f exact=%.6f rel err=%.3f' % (var[i], float(ex_var[i]), abs(var[i] - float(ex_var[i])) / float(ex_var[i])))
mean_ok = max(abs(mu[i] - float(ex_mean[i])) for i in range(3)) < 1e-9
var_bad = min(abs(var[i] - float(ex_var[i])) for i in range(3)) > 1e-3
print('means exact:', mean_ok, '| variances wrong:', var_bad)
assert mean_ok and var_bad

# Vacuity: a trivial exact identity satisfies the stated criteria, since the spec names no target.
trivial = (F(1, 3) + F(1, 6) == F(1, 2))
print('trivial exact identity passes zero-approximation check:', trivial)
assert trivial
print('PROOF: criteria are satisfiable by unrelated claims; also BP correctness is ambiguous (means exact, variances not).')
