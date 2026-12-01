from fractions import Fraction as F

N = F(60)

def quadratic(N):
    phi2 = 4 * N
    eps = F(2) / phi2
    eta = F(2) / phi2
    return 1 - 6 * eps + 2 * eta, 16 * eps

def alpha_attractor(N, alpha):
    return 1 - F(2) / N, 12 * alpha / N**2

def starobinsky(N):
    return alpha_attractor(N, F(1))

def higgs_xi(N):
    return alpha_attractor(N, F(1))

q = quadratic(N)
s = starobinsky(N)
h = higgs_xi(N)
alpha_star = 2 * N / 3
a = alpha_attractor(N, alpha_star)

print('N =', N)
print('quadratic m^2 phi^2   (ns, r) =', q)
print('Starobinsky R^2       (ns, r) =', s)
print('Higgs xi-inflation    (ns, r) =', h)
print('alpha-attractor a=%s (ns, r) =' % alpha_star, a)

# Exact (zero-approximation) equality of observables between different fields
assert s[0] == h[0] == q[0] == a[0]
assert s == h
assert a == q
print('Starobinsky vs Higgs: identical (ns, r) exactly:', s == h)
print('Quadratic vs alpha-attractor(alpha=40): identical exactly:', a == q)
print('Quadratic vs Starobinsky: ns equal =', q[0] == s[0], ', r differ =', float(q[1]), 'vs', float(s[1]))

# Any target r is hit exactly by choosing alpha rationally
for target in [F(1, 1000), F(1, 100), F(7, 50)]:
    al = target * N**2 / 12
    assert alpha_attractor(N, al)[1] == target
    print('target r =', target, '-> alpha =', al, 'reproduces it exactly')

print('PROOF: exact numeric checks of (ns, r) cannot identify a unique inflaton;')
print('distinct fields/potentials pass identically, and a free parameter fits any r.')
