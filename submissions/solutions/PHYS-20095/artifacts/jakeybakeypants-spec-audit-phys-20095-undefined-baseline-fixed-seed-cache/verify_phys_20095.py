import random, time, math

# Pure-stdlib surrogate of a second-kind (CFIE-like) Nystrom system  (0.5*I + K) x = b.
# PHYS-20095 gives no instance, baseline, metric or tolerance, so we show what the
# criterion 'fixed-seed benchmark objectively beating the public baseline' admits.
N = 40

def make_system(seed, n=N):
    rng = random.Random(seed)
    K = [[complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) / n for _ in range(n)] for _ in range(n)]
    b = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(n)]
    return K, b

def norm(v):
    return math.sqrt(sum(abs(t) ** 2 for t in v))

def matvec(K, x):
    return [sum(r * xi for r, xi in zip(row, x)) for row in K]

def direct(K, b):
    n = len(b)
    A = [list(K[i]) + [b[i]] for i in range(n)]
    for i in range(n):
        A[i][i] += 0.5
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            for k in range(c, n + 1):
                A[r][k] -= f * A[c][k]
    x = [0j] * n
    for i in range(n - 1, -1, -1):
        s = A[i][n] - sum(A[i][k] * x[k] for k in range(i + 1, n))
        x[i] = s / A[i][i]
    return x

def richardson(K, b, tol, maxit=500):
    x = [2 * t for t in b]
    nb = norm(b)
    for it in range(maxit):
        Kx = matvec(K, x)
        res = [b[i] - 0.5 * x[i] - Kx[i] for i in range(len(b))]
        if norm(res) / nb < tol:
            return x, it
        x = [x[i] + 2 * res[i] for i in range(len(b))]
    return x, maxit

def relerr(x, xr):
    return norm([a - c for a, c in zip(x, xr)]) / norm(xr)

CHEAT_SEED = 12345
K, b = make_system(CHEAT_SEED)
xref = direct(K, b)
MEMORIZED = list(xref)  # answer baked into the 'container'

# 1) Metric ambiguity: the statement never says WHICH quantity must beat the baseline.
xb, it_b = richardson(K, b, 1e-10)
xc, it_c = richardson(K, b, 1e-2)
err_b, err_c = relerr(xb, xref), relerr(xc, xref)
print('baseline  (tol 1e-10): iterations=%d  rel_error=%.3e' % (it_b, err_b))
print('contender (tol 1e-2 ): iterations=%d  rel_error=%.3e' % (it_c, err_c))
assert it_c < it_b and err_c > 1e3 * max(err_b, 1e-16)
print('=> contender BEATS baseline on cost and LOSES by >1e3x on accuracy; verdict depends on unstated metric')

# 2) Fixed-seed overfitting: constant-output solver returns the memorized vector.
t0 = time.perf_counter()
cheat_x = MEMORIZED
t_cheat = time.perf_counter() - t0
err_cheat = relerr(cheat_x, xref)
print('cheater on the fixed seed: iterations=0 time=%.1e s rel_error=%.3e' % (t_cheat, err_cheat))
assert err_cheat <= err_b and 0 < it_b
print('=> cheater weakly dominates the baseline on cost AND error on the fixed-seed instance, with no solver')

# 3) Held-out instances expose the cheater (no hidden-instance or seed requirement in the spec).
errs = []
base_errs = []
for s in range(1, 21):
    Ks, bs = make_system(s)
    xr = direct(Ks, bs)
    errs.append(relerr(MEMORIZED, xr))
    xs, _ = richardson(Ks, bs, 1e-10)
    base_errs.append(relerr(xs, xr))
print('held-out seeds 1-20: cheater min rel_error=%.3f ; baseline max rel_error=%.3e' % (min(errs), max(base_errs)))
assert min(errs) > 0.5 and max(base_errs) < 1e-8
print('RESULT: criteria admit a lookup-table pass on the fixed seed and an accuracy-vs-cost metric flip; spec is exploitable.')
