import math
from fractions import Fraction

# PHYS-21345 spec audit repro.
# Stated criterion: 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric
# verification with zero approximation'.  The catalog statement contains no
# concrete claim, and the underlying physics (a minimum time step, taken as
# the Planck time) depends on empirical constants and on convention choices.

print('=== Part 1: literal zero-approximation verifier accepts unrelated claims ===')

def literal_exact_verifier(lhs, rhs):
    # exact rational equality, zero tolerance: the stated criterion taken literally
    return lhs == rhs

unrelated = {
    '1/3 + 1/6 == 1/2': (Fraction(1, 3) + Fraction(1, 6), Fraction(1, 2)),
    'sum_{k<=100} k^3 == (100*101/2)^2': (sum(k**3 for k in range(1, 101)), (100 * 101 // 2) ** 2),
    '(7+5)^2 == 49+70+25 - 49 + 49 - 25 + 25 - 70 + 70': ((7 + 5) ** 2, 49 + 70 + 25 - 49 + 49 - 25 + 25 - 70 + 70),
}
all_ok = True
for name, (l, r) in unrelated.items():
    ok = literal_exact_verifier(l, r)
    all_ok = all_ok and ok
    print('  payload', repr(name), '-> accepted:', ok)
print('Unrelated exact identities all verify:', all_ok)
assert all_ok
print('None of these mention a time step, causal structure, entropy production or gravitons;')
print('the criterion has no hook tying a payload to PHYS-21345.')

print()
print('=== Part 2: the physical quantity is not exactly defined ===')
c = 299792458                      # exact in SI
hbar_exact = Fraction('1.054571817e-34')   # exact in SI since 2019
G_2014 = Fraction('6.67408e-11')   # CODATA 2014 (rel. unc. 4.7e-5)
G_2018 = Fraction('6.67430e-11')   # CODATA 2018/2022 (rel. unc. about 2e-5)

def tP(G, hb):
    return math.sqrt(float(hb * G / Fraction(c) ** 5))

t14 = tP(G_2014, hbar_exact)
t18 = tP(G_2018, hbar_exact)
print('  t_P (G CODATA2014) = %.9e s' % t14)
print('  t_P (G CODATA2018) = %.9e s' % t18)
rel_G = abs(t14 - t18) / t18
print('  relative disagreement from G alone = %.3e' % rel_G)
assert 1e-6 < rel_G < 1e-4

# convention ambiguity: h vs hbar, and reduced (8 pi G) Planck units
t_h = tP(G_2018, 2 * Fraction(math.pi) * hbar_exact) if False else math.sqrt(2 * math.pi) * t18
t_red = math.sqrt(8 * math.pi) * t18
print('  t with h instead of hbar      = %.9e s  (ratio %.6f = sqrt(2 pi))' % (t_h, t_h / t18))
print('  t with 8 pi G (reduced units) = %.9e s  (ratio %.6f = sqrt(8 pi))' % (t_red, t_red / t18))
assert math.isclose(t_h / t18, math.sqrt(2 * math.pi), rel_tol=1e-12)
assert math.isclose(t_red / t18, math.sqrt(8 * math.pi), rel_tol=1e-12)
print('  spread across conventions: factor %.4f' % (t_red / t18))

# exact-arithmetic view: t_P^2 is rational for decimal inputs; is t_P rational?
for label, G in (('G2014', G_2014), ('G2018', G_2018)):
    q = hbar_exact * G / Fraction(c) ** 5
    n, d = q.numerator, q.denominator
    sq = (math.isqrt(n) ** 2 == n) and (math.isqrt(d) ** 2 == d)
    print('  %s: t_P^2 is a rational square (so t_P exactly representable)? %s' % (label, sq))

print()
print('=== Part 3: tolerance is unspecified, so verdicts flip ===')
claim = t18   # a 'minimum time step' claim built with the 2018 constant
for tol in (1e-3, 1e-4, 1e-6, 1e-9):
    p14 = math.isclose(claim, t14, rel_tol=tol)
    p18 = math.isclose(claim, t18, rel_tol=tol)
    print('  rel_tol=%.0e  vs G2014 data: %-5s  vs G2018 data: %s' % (tol, p14, p18))
assert math.isclose(claim, t14, rel_tol=1e-4)
assert not math.isclose(claim, t14, rel_tol=1e-6)
assert not math.isclose(claim, t_red, rel_tol=1e-2)
print()
print('CONCLUSION: tier1_formal / exact_numeric_verifier / zero approximation is')
print('incompatible with an empirical-constant, convention-dependent target, and the')
print('criterion accepts unrelated exact identities because no claim is formalized.')
