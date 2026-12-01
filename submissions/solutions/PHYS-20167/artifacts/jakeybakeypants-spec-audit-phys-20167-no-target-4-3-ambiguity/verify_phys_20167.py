from fractions import Fraction as F

# Units: c = 1, K = q^2/(4 pi eps0) = 1, shell radius a (rational).
# Classical charged shell moving slowly with velocity v.

def avg_sin2():
    # (1/2) * integral_{-1}^{1} (1 - x^2) dx, computed exactly
    integral = F(2) - F(2, 3)
    return integral / 2

def field_energy(a):
    # U = (eps0/2) * integral E^2 dV = K/(2a)
    return F(1) / (2 * a)

def field_momentum_over_v(a):
    # p = eps0 * integral (E x B) dV with B = v x E / c^2
    # E x (v x E) = E^2 v - (E.v) E ; angular average gives E^2 v (1 - 1/3) = E^2 v <sin^2>
    # eps0 * integral_{r>a} E^2 dV = K * integral_a^inf r^-2 dr = K / a
    radial = F(1) / a
    return radial * avg_sin2()

def stress_correction_over_v(a):
    # Poincare-stress contribution (non-electromagnetic cohesive stress),
    # which by the virial/stress-trace identity carries -U/3 per unit v
    return -field_energy(a) / 3

print('Exact rational audit of a classical charged shell (no approximation anywhere):')
results = {}
for a in [F(1), F(1, 2), F(7, 3), F(10)]:
    U = field_energy(a)
    pf = field_momentum_over_v(a)
    ratio_EM = pf / U
    total = pf + stress_correction_over_v(a)
    ratio_total = total / U
    results[a] = (ratio_EM, ratio_total)
    print(f'a={a}: U={U}, p_EM/v={pf}, (p_EM/v)/(U/c^2)={ratio_EM}, with Poincare stress -> {ratio_total}')

claimA = {r[0] for r in results.values()}
claimB = {r[1] for r in results.values()}
print('Claim A (momentum of non-radiating field, EM only): m_eff = (4/3) U/c^2 ->', claimA)
print('Claim B (covariant, including cohesive stress):     m_eff = 1 * U/c^2 ->', claimB)

assert claimA == {F(4, 3)}
assert claimB == {F(1)}
assert F(4, 3) != F(1)

print()
print('Both mutually incompatible claims are produced by zero-approximation exact rational')
print('arithmetic, and both satisfy the stated criterion (exact algebraic/numeric verification')
print('with zero approximation). The spec names no target quantity, no definition of')
print('field momentum (Abraham/Lorentz vs covariant with stresses), no model (shell, point')
print('charge, regularization), and no expected value, so exact_numeric_verifier cannot')
print('distinguish a correct from an incorrect answer. A trivially true identity is accepted.')
print('LOOPHOLE DEMONSTRATED: 4/3 vs 1 discrepancy =', F(4, 3) - F(1))
