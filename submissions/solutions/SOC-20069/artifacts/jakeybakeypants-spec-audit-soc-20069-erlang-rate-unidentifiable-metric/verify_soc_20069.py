import cmath
import math


def matmul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def charpoly(A):
    # Faddeev-LeVerrier: monic polynomial x^n + c1 x^(n-1) + ... + cn
    n = len(A)
    I = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    M = [[0.0] * n for _ in range(n)]
    coeffs = [1.0]
    for k in range(1, n + 1):
        AM = matmul(A, M)
        M = [[AM[i][j] + coeffs[-1] * I[i][j] for j in range(n)] for i in range(n)]
        AM2 = matmul(A, M)
        tr = sum(AM2[i][i] for i in range(n))
        coeffs.append(-tr / k)
    return coeffs


def roots(coeffs):
    n = len(coeffs) - 1
    z = [(0.4 + 0.9j) ** k for k in range(n)]
    def p(x):
        v = 0
        for c in coeffs:
            v = v * x + c
        return v
    for _ in range(2000):
        new = []
        for i in range(n):
            d = 1
            for j in range(n):
                if i != j:
                    d *= (z[i] - z[j])
            new.append(z[i] - p(z[i]) / d)
        z = new
    return z


def stationary(Q):
    n = len(Q)
    # solve pi Q = 0, sum(pi)=1 : rows of Q^T, last row replaced by ones
    A = [[Q[j][i] for j in range(n)] for i in range(n)]
    A[-1] = [1.0] * n
    b = [0.0] * (n - 1) + [1.0]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[piv] = A[piv], A[c]
        b[c], b[piv] = b[piv], b[c]
        for r in range(n):
            if r != c:
                f = A[r][c] / A[c][c]
                A[r] = [A[r][k] - f * A[c][k] for k in range(n)]
                b[r] -= f * b[c]
    return [b[i] / A[i][i] for i in range(n)]


def gap(Q):
    rs = roots(charpoly(Q))
    nz = [r for r in rs if abs(r) > 1e-7]
    return min(-r.real for r in nz)


lam = 1.0
mean = 1.0  # all service laws below have mean 1, so rho = 1

# Single-server Erlang loss system M/G/1/0 with phase-type service (exact CTMC).
# (a) exponential service, mean 1: states {idle, busy}
Qexp = [[-lam, lam], [1.0, -1.0]]
# (b) Erlang-2 service, mean 1 (two phases of rate 2)
Qerl = [[-lam, lam, 0.0], [0.0, -2.0, 2.0], [2.0, 0.0, -2.0]]


def hyper(p, mu2=2.0):
    mu1 = p * mu2 / (mu2 - (1 - p) * mean * mu2 / 1.0 * 1.0) if False else 2 * p / (1 + p)
    # mean = p/mu1 + (1-p)/mu2 = 1 with mu2 = 2  ->  mu1 = 2p/(1+p)
    m = p / mu1 + (1 - p) / mu2
    assert abs(m - mean) < 1e-12, m
    return [[-lam, lam * p, lam * (1 - p)], [mu1, -mu1, 0.0], [mu2, 0.0, -mu2]]


print('Erlang-Sevastyanov insensitivity: stationary law depends only on the mean of service time.')
print('Open problem asks about the RATE of convergence, but the statement never fixes the metric, initial law, n, or service class.')
print()
rows = []
rows.append(('exponential', Qexp))
rows.append(('erlang-2', Qerl))
for p in (0.5, 0.1, 0.01, 0.001):
    rows.append(('hyperexp p=%g' % p, hyper(p)))

busy = []
gaps = []
for name, Q in rows:
    pi = stationary(Q)
    pb = 1.0 - pi[0]
    g = gap(Q)
    busy.append(pb)
    gaps.append(g)
    print('%-18s mean=1  stationary P(busy)=%.12f  spectral gap=%.6f' % (name, pb, g))

rho_over = lam * mean / (1 + lam * mean)
print()
print('Erlang-B(1 server, rho=1) = %.12f' % rho_over)
assert all(abs(b - rho_over) < 1e-9 for b in busy), 'stationary law should be insensitive'
# closed form check for Erlang-2: nonzero eigenvalues are -(5 +- i*sqrt7)/2
assert abs(gaps[1] - 2.5) < 1e-6 and abs(gaps[0] - 2.0) < 1e-6
assert gaps[-1] < 0.05 * gaps[0]
print('Same mean + identical stationary law, but gap ranges from %.4f to %.4f (ratio %.1fx).' % (max(gaps), min(gaps), max(gaps) / min(gaps)))
print('Hence the "rate of convergence" is NOT determined by the stated data; it tends to 0 along a fixed-mean family,')
print('and heavy-tailed service (finite mean) has no exponential rate at all.')
print('A finite exact-numeric instance (e.g. Erlang-2 gap = 5/2) satisfies "zero approximation" yet resolves nothing about the general claim.')
print('PROOF OF AMBIGUITY: PASS')
