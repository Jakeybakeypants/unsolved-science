from fractions import Fraction as F
from math import comb


def catalog_law(p, q_pro, q_retro):
    pro = p * q_pro
    retro = (1 - p) * q_retro
    return pro, retro, 1 - pro - retro


def count_probability(law, counts):
    pro, retro, missing = counts
    multiplicity = comb(sum(counts), pro) * comb(retro + missing, retro)
    return multiplicity * law[0]**pro * law[1]**retro * law[2]**missing


p_a, p_b = F(9, 10), F(1, 10)
a = catalog_law(p_a, F(1, 18), F(1, 2))
b = catalog_law(p_b, F(1, 2), F(1, 18))
assert a == b == (F(1, 20), F(1, 20), F(9, 10))
completeness = a[0] + a[1]
selected_fraction = a[0] / completeness
assert completeness == F(1, 10) and selected_fraction == F(1, 2)

# Exhaustively compare all count outcomes for 20 independent targets.
n = 20
tv = sum((abs(count_probability(a, (i, j, n - i - j)) - count_probability(b, (i, j, n - i - j))) for i in range(n + 1) for j in range(n - i + 1)), F(0)) / 2
assert tv == 0

# The triangle inequality gives this lower bound on worst-case expected absolute error.
gap = abs(p_a - p_b)
assert gap == F(4, 5)
print('Exact observable probabilities (prograde, retrograde, no pole):', ', '.join(map(str, a)))
print('Known completeness:', completeness)
print('Prograde fraction among measured poles:', selected_fraction)
print('Intrinsic prograde fractions:', p_a, 'versus', p_b)
print('Total variation for all count outcomes at N = 20:', tv)
print('Equal one-target laws imply equal independent catalog laws for every N.')
print('Worst-case expected absolute error lower bound:', gap / 2)
