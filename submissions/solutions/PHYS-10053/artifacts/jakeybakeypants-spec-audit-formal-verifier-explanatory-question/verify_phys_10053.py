import math
from fractions import Fraction

# PHYS-10053 spec audit: 'Kuiper cliff'
# Spec: tier1_formal / exact_numeric_verifier, 'zero approximation',
# statement: 'why does the number of objects fall off beyond 50 AU?'

aN = 30.07  # Neptune semi-major axis, AU

print('=== 1. Quantitative anchor in the statement is inconsistent ===')
for p, q in [(3, 2), (2, 1), (5, 2)]:
    a = aN * (p / q) ** (2.0 / 3.0)
    print(f'  {p}:{q} resonance with Neptune at a = {a:.2f} AU')
ratio_50 = (50.0 / aN) ** 1.5
print(f'  Period ratio at exactly 50 AU = {ratio_50:.3f} (not a resonance)')
print('  Observed cliff is near the 2:1 resonance (~47.7 AU), not at 50 AU.')
assert abs(aN * 2 ** (2 / 3) - 47.7) < 0.1
assert abs(ratio_50 - 2) > 0.1

print('\n=== 2. A trivially passing exact-arithmetic check explains nothing ===')
# Any 'exact' certificate is just Kepler's third law in rationals:
# P_N/P_obj = 1/2  <=>  (a_obj/aN)^3 = 4 exactly (a rational identity).
PN = Fraction(1)
Pobj = Fraction(2)
cube_ratio = (Pobj / PN) ** 2  # (a/aN)^3 = (P/PN)^2
print(f'  Exact rational check: (a_2:1/aN)^3 = {cube_ratio} -> passes with zero approximation')
assert cube_ratio == 4
# But a itself is irrational (2^(2/3)), so the actual radius cannot be a
# zero-approximation numeric answer. The verifier can only certify an
# identity unrelated to 'why the cliff exists'.
print(f'  Actual radius 2^(2/3)*aN = {aN*2**(2/3):.6f} AU is irrational-scaled;')
print('  a zero-approximation check cannot certify it, and the rational identity')
print('  accepted instead does not address the astrophysical question.')

print('\n=== 3. Observational selection effect mimics the cliff ===')
# Reflected-light flux ~ D^2 / r^4 -> minimum detectable D_min ~ r^2.
# Cumulative size distribution N(>D) ~ D^-(q-1); take q = 4.5 (cumulative slope 3.5).
# With a UNIFORM true population (no cliff), detected counts scale as r^(-2(q-1)).
q = 4.5
for r1, r2 in [(40.0, 50.0), (45.0, 55.0)]:
    dmag = 2.5 * math.log10((r2 / r1) ** 4)
    frac = (r2 / r1) ** (-2 * (q - 1))
    print(f'  {r1:.0f} -> {r2:.0f} AU: {dmag:.2f} mag fainter; '
          f'detected fraction of a uniform population falls to {frac:.3f}')
assert (50 / 40) ** (-2 * (q - 1)) < 0.25
print('  => a ~4-5x drop in raw counts over 40->50 AU arises with NO real cliff.')
print('  The spec does not state a size cut, completeness correction, survey')
print('  selection, or whether counts are per-AU, surface density, or cumulative.')

print('\nCONCLUSION: the spec (a) asks an explanatory/empirical question but')
print('demands formal-proof/exact-numeric verification, (b) uses a 50 AU anchor that')
print('matches no resonance, and (c) defines no observable, so any passing')
print('artifact is either a rational identity or an unfalsifiable narrative.')
