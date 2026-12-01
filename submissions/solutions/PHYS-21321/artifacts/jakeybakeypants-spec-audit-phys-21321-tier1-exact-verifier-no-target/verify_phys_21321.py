import math
from fractions import Fraction

# PHYS-21321: tier1_formal + exact_numeric_verifier, but the statement states no
# concrete claim, so 'exact verification with zero approximation' is vacuous
# and any trivially true exact identity passes. Also, a model-building paper
# (quark structure / proton-neutron model) has no exact target quantity.

def exact_numeric_verifier(claim_lhs, claim_rhs):
    # models the criteria: exact, zero approximation
    return claim_lhs == claim_rhs

# 1) Vacuous pass: exact charge arithmetic for the standard proton/neutron
# (uud, udd) is trivially exact and would be accepted as 'verification'
# although it says nothing about the paper's new quark-structure model.
qu, qd = Fraction(2, 3), Fraction(-1, 3)
proton = 2 * qu + qd
neutron = qu + 2 * qd
print('proton charge exact:', proton, exact_numeric_verifier(proton, Fraction(1)))
print('neutron charge exact:', neutron, exact_numeric_verifier(neutron, Fraction(0)))

# 2) Same verifier accepts an alternative, mutually incompatible 'model'
# (rishon-like preon charges) giving the same exact totals: the spec cannot
# discriminate between models, so the check is non-identifying.
T, V = Fraction(1, 3), Fraction(0)
# up = TTV-type (2/3), down = TVV-type permutations summing to -1/3 using anti-T
up = T + T + V
down = -T + V + V
p2 = 2 * up + down
n2 = up + 2 * down
print('preon model proton:', p2, exact_numeric_verifier(p2, Fraction(1)))
print('preon model neutron:', n2, exact_numeric_verifier(n2, Fraction(0)))

# 3) Spec has no target: empty/unspecified input structure. Any tautology passes.
taut = exact_numeric_verifier(Fraction(1, 7) * 7, Fraction(1))
print('tautology accepted as exact verification:', taut)

# 4) Real physics quantities are not exact: proton/neutron mass ratio is
# measured, so 'zero approximation' cannot apply to any empirical prediction.
mp, mn = 938.27208816, 939.56542052  # MeV, CODATA-like
r = mp / mn
print('m_p/m_n float =', r, ' exactly representable as rational? only by fiat:',
      Fraction(r).limit_denominator(10**6))
assert proton == 1 and neutron == 0 and p2 == 1 and n2 == 0 and taut
print('RESULT: exact verifier passes two incompatible models and a tautology -> vacuous spec')
