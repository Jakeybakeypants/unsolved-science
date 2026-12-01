import math
from fractions import Fraction

# MATH-10148 spec: 'can the classical isoperimetric inequality ... be extended to spaces
# of nonpositive curvature, known as Cartan-Hadamard manifolds?'
# The statement never fixes: dimension n, completeness, simple connectivity, the sharp
# (Euclidean) constant, or what counts as a proof of the conjecture.

print('=== 1. Without simple connectivity, nonpositively curved spaces violate the inequality ===')
# Flat cylinder S^1(c) x R has K = 0 (nonpositive, complete, NOT simply connected).
# Domain Omega = S^1(c) x [0,h]: perimeter P = 2c, area A = c*h.
# Euclidean inequality in dim 2: P^2 >= 4*pi*A.
c = Fraction(1)
h = Fraction(1)
P2 = (2 * c) ** 2            # exact: 4
A = c * h
# pi > 3 exactly, so 4*pi*A > 12*A = 12 for c=h=1; no floating point needed.
lower_bound_4piA = 12 * A
print('P^2 =', P2, ' but 4*pi*A > ', lower_bound_4piA, '-> inequality FAILS (exact rational bound)')
assert P2 < lower_bound_4piA
for hh in [1, 10, 100, 10**6]:
    P = 2.0
    Aa = float(hh)
    print(f'  h={hh:>8}: P^2/(4 pi A) = {P*P/(4*math.pi*Aa):.3e}  (Euclid requires >= 1)')

# Flat square torus T^2 = R^2/(L Z)^2 : K=0, compact. Omega = torus minus small disk r.
L = 1.0
for r in [0.1, 0.01, 0.001]:
    A_t = L * L - math.pi * r * r
    P_t = 2 * math.pi * r
    print(f'  torus minus disk r={r}: P^2/(4 pi A) = {P_t**2/(4*math.pi*A_t):.3e}')
    assert P_t**2 < 4 * math.pi * A_t

print()
print('=== 2. Finite numeric check on hyperbolic disks passes trivially (not a proof) ===')
# H^2 (K=-1): L = 2 pi sinh r, A = 2 pi (cosh r - 1); exactly L^2 = 4 pi A + A^2.
ok = True
for r in [0.1, 0.5, 1, 2, 3, 5]:
    Lr = 2 * math.pi * math.sinh(r)
    Ar = 2 * math.pi * (math.cosh(r) - 1)
    d = Lr**2 - 4 * math.pi * Ar
    ok &= d >= 0 and abs(d - Ar**2) <= 1e-9 * max(1.0, Ar**2)
    print(f'  r={r}: L^2-4piA={d:.6e}, A^2={Ar**2:.6e}')
print('All sampled hyperbolic disks satisfy the inequality:', ok)
print('An exact_numeric_verifier with finite examples would accept this, yet it says nothing about all manifolds.')

print()
print('=== 3. Spec ignores that n=2 (Weil 1926), n=3 (Kleiner 1992), n=4 (Croke 1984) are already proved ===')
print('Open case is only n>=5 in general; the spec has no dimension parameter, so a n=2 write-up could be claimed as a solution.')
