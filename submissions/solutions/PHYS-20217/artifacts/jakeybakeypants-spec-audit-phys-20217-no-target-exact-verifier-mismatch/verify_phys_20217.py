from fractions import Fraction as F
import math

# Literal implementation of the catalog criterion for PHYS-20217:
# 'exact algebraic/numeric verification with zero approximation'.
# The spec names no target quantity, reference value, convention or input
# schema, so the only possible check is exact equality of whatever the
# submitter supplies.
def exact_numeric_verifier(claim):
    return claim['lhs'] == claim['rhs']

x = F(1, 10)  # thermal vorticity omega/T, a typical order of magnitude for Lambda polarization

claims = {
    'tautology 1=1 labelled spin-polarization solution': {'lhs': F(1), 'rhs': F(1)},
    'arithmetic 2+2=4 labelled spin-hydrodynamics result': {'lhs': F(2) + F(2), 'rhs': F(4)},
    'linear P = x/2 (defined as itself)': {'lhs': x / 2, 'rhs': x / 2},
    'cubic P = x/2 - x^3/24 (defined as itself)': {'lhs': x / 2 - x**3 / 24, 'rhs': x / 2 - x**3 / 24},
}
print('--- Part 1: verifier has no target, so anything self-consistent passes ---')
for name, c in claims.items():
    print(f'{name:58s} -> accepted={exact_numeric_verifier(c)}')
assert all(exact_numeric_verifier(c) for c in claims.values())

print()
print('--- Part 2: mutually incompatible P(omega/T) models both pass ---')
P_lin = x / 2
P_cub = x / 2 - x**3 / 24
P_true = math.tanh(float(x) / 2)  # exact spin-1/2 result for rho ~ exp(omega.S/T)
print('P_linear  =', P_lin, '=', float(P_lin))
print('P_cubic   =', P_cub, '=', float(P_cub))
print('P_tanh    =', P_true)
print('P_linear == P_cubic ?', P_lin == P_cub)
print('relative gap linear vs tanh = %.3e' % (abs(float(P_lin) - P_true) / P_true))
print('relative gap cubic  vs tanh = %.3e' % (abs(float(P_cub) - P_true) / P_true))
assert P_lin != P_cub

print()
print('--- Part 3: genuine zero-approximation check is impossible in exact arithmetic ---')
# tanh(r) is irrational for every nonzero rational r (Lindemann-Weierstrass),
# so no Fraction equals the physical P. Any rational candidate has a nonzero gap.
best_gap = min(abs(float(c) - P_true) for c in (P_lin, P_cub))
print('smallest rational-candidate gap to tanh(x/2) = %.3e (never zero)' % best_gap)
assert best_gap > 0
print('Only truncated series can be verified exactly, which contradicts the phrase "zero approximation".')

print()
print('--- Part 4: float vs exact adapter semantics are unspecified ---')
print('float: 0.1+0.2 == 0.3 ->', 0.1 + 0.2 == 0.3)
print('Fraction: 1/10+2/10 == 3/10 ->', F(1, 10) + F(2, 10) == F(3, 10))
print('math.isclose(0.1+0.2, 0.3) ->', math.isclose(0.1 + 0.2, 0.3))
print('The same identity is accepted or rejected depending on undeclared numeric type or tolerance.')

print()
print('--- Part 5: measured polarization cannot meet an exact criterion ---')
# Illustrative measurement with a finite statistical error; any exact comparison with a
# real-valued datum is either never satisfied or satisfied only by choosing the tolerance.
meas, err = 0.0120, 0.0015
for cand, nm in ((float(P_lin), 'linear'), (float(P_cub), 'cubic'), (P_true, 'tanh')):
    print(f'{nm:7s} model {cand:.6f}: exact==measured? {cand == meas}; within 1 sigma? {abs(cand - meas) <= err}')

print()
print('CONCLUSION: PHYS-20217 has no formal target, so the tier1_formal/exact_numeric_verifier')
print('pairing accepts vacuous or mutually contradictory claims and cannot test the actual')
print('open physics (spin-polarization puzzles, spin hydrodynamics).')
