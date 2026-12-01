from fractions import Fraction as F
import math

# Stdlib-only demonstration (no third-party imports).
# Point: PHYS-21158 is a review of an empirical atmospheric-boundary-layer topic,
# yet it is tagged tier1_formal / exact_numeric_verifier with the generic criterion
# 'formal proof or exact algebraic/numeric verification with zero approximation'.
# No target proposition is stated, so a trivially true exact identity about the
# textbook Prandtl slope-flow model satisfies the letter of the criterion.
# The same textbook model is also unidentifiable from wind data alone.

def cmul(a, b):
    return (a[0]*b[0] - a[1]*b[1], a[0]*b[1] + a[1]*b[0])

# --- Part 1: exact, zero-approximation 'verification' that says nothing about the open questions ---
z = (F(-1), F(1))            # exponent (-1+i): u = Im exp((-1+i) lam n) = exp(-lam n) sin(lam n)
z2 = cmul(z, z)
z4 = cmul(z2, z2)
assert z2 == (F(0), F(-2))
assert z4 == (F(-4), F(0))
print('Part 1: exact Gaussian-rational identity ((-1+i)^4 = -4) holds => u""" = -4 lam^4 u')
print('  for ANY lam; this passes an exact-verification criterion with no data, no closure,')
print('  no turbulence physics, and no link to any open question of the source review.')

# --- Part 2: exact check of constant-K Prandtl model, two different physical parameter sets ---
# K_m u'' = -b sin(a);  K_h b'' = N^2 sin(a) u,  with u = A Im(w), b = c Re(w), w = exp((-1+i) lam n)
# u'' = -2 lam^2 Re(w);  b'' = 2 lam^2 c Im(w).  Take K_m = K_h = 1 so lam^2 = N sin(a)/2 is rational.
def prandtl(N, s, b0, Km=F(1), Kh=F(1)):
    lam2 = N * s / 2                  # valid for Km = Kh = 1
    A = b0 / N                        # A = b0/(N sqrt(Pr)), Pr = 1
    c = 2 * Km * A * lam2 / s         # buoyancy amplitude
    assert c == b0
    # momentum equation coefficient: -2 lam^2 == -c s / Km
    assert -2 * lam2 == -c * s / Km
    # buoyancy equation coefficient: 2 lam^2 c == N^2 s A / Kh
    assert 2 * lam2 * c == N**2 * s * A / Kh
    return lam2, A, c

setA = dict(N=F(1), s=F(4, 5), b0=F(1))   # stratification N, slope sin(a), surface buoyancy b0
setB = dict(N=F(2), s=F(2, 5), b0=F(2))   # different N, different slope angle, different forcing
lamA2, A_A, cA = prandtl(**setA)
lamB2, A_B, cB = prandtl(**setB)
print('\nPart 2: both parameter sets satisfy the Prandtl ODEs EXACTLY (Fraction arithmetic)')
print('  set A: N=%s sin(a)=%s b0=%s -> lam^2=%s A=%s' % (setA['N'], setA['s'], setA['b0'], lamA2, A_A))
print('  set B: N=%s sin(a)=%s b0=%s -> lam^2=%s A=%s' % (setB['N'], setB['s'], setB['b0'], lamB2, A_B))
assert (lamA2, A_A) == (lamB2, A_B)
assert cA != cB

lamA = math.sqrt(lamA2.numerator / lamA2.denominator)
lamB = math.sqrt(lamB2.numerator / lamB2.denominator)
Af = A_A.numerator / A_A.denominator
maxdiff = 0.0
for i in range(0, 201):
    n = i * 0.05
    uA = Af * math.exp(-lamA * n) * math.sin(lamA * n)
    uB = Af * math.exp(-lamB * n) * math.sin(lamB * n)
    maxdiff = max(maxdiff, abs(uA - uB))
print('  max |u_A(n) - u_B(n)| over 201 heights = %.3e (identical slope-wind profile)' % maxdiff)
print('  but surface buoyancy differs by factor %s, stratification by %s, slope angle by %s' % (cB / cA, setB['N'] / setA['N'], setB['s'] / setA['s']))
assert maxdiff == 0.0

print('\nCONCLUSION: (1) tier1_formal/exact_numeric_verifier has no target proposition to verify, so trivial exact')
print('identities about an idealised model pass; (2) wind-profile observables do not identify N, slope angle,')
print('surface forcing, so any exact check cannot discriminate physical hypotheses.')
