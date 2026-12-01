import math


def exact(x, eps):
    # Exact solution of -eps*u'' + u' = 1 on (0,1), u(0)=u(1)=0 (boundary layer at x=1)
    return x - (math.exp((x - 1.0) / eps) - math.exp(-1.0 / eps)) / (1.0 - math.exp(-1.0 / eps))


def central_solution(N, eps):
    # Central differences on a uniform mesh, solved with the Thomas algorithm (pure Python)
    h = 1.0 / N
    lo = -eps / h**2 - 1.0 / (2 * h)
    di = 2.0 * eps / h**2
    up = -eps / h**2 + 1.0 / (2 * h)
    n = N - 1
    a = [lo] * n
    b = [di] * n
    c = [up] * n
    d = [1.0] * n
    for i in range(1, n):
        w = a[i] / b[i - 1]
        b[i] -= w * c[i - 1]
        d[i] -= w * d[i - 1]
    u = [0.0] * n
    u[-1] = d[-1] / b[-1]
    for i in range(n - 2, -1, -1):
        u[i] = (d[i] - c[i] * u[i + 1]) / b[i]
    return [0.0] + u + [0.0]


def max_err(N, eps):
    u = central_solution(N, eps)
    h = 1.0 / N
    return max(abs(u[i] - exact(i * h, eps)) for i in range(N + 1))


# Finite 'certificate' grid: the cell-Peclet number h/(2 eps) < 1 everywhere.
eps_grid = [1.0, 0.5, 0.1, 0.05]
N_grid = [16, 32, 64, 128]
C = 0.0
print('Finite certificate grid (central differencing, claim: err <= C/N for all eps):')
for eps in eps_grid:
    for N in N_grid:
        e = max_err(N, eps)
        C = max(C, e * N)
        print('  eps=%-5g N=%-4d max nodal err=%.3e  err*N=%.3e' % (eps, N, e, e * N))
print('Constant fitted on finite grid: C = %.4f  -> all grid checks pass the claim err <= C/N' % C)

print()
print('Same scheme, same claim, outside the finite grid (eps -> 0):')
bad = []
for eps in [1e-4, 1e-6]:
    for N in [128, 512]:
        e = max_err(N, eps)
        bound = C / N
        print('  eps=%-6g N=%-4d err=%.3e  claimed bound C/N=%.3e  ratio=%.1f' % (eps, N, e, bound, e / bound))
        bad.append((e, bound))

assert all(e > 0.1 for e, _ in bad), 'expected O(1) error for eps << h'
assert all(e > 10 * b for e, b in bad), 'expected violation of fitted bound'
print()
print('RESULT: a finite exact/numeric check of a uniform-in-eps convergence claim passes on')
print('a chosen (eps,N) grid, yet the claim is false (error stays O(1) as eps->0, no decay with N).')
print('The spec has no quantifier over eps, no scheme/mesh/norm and no formal statement, so a verifier')
print('that accepts finite exact checks can be satisfied by an eps-grid chosen to avoid the failure regime.')
