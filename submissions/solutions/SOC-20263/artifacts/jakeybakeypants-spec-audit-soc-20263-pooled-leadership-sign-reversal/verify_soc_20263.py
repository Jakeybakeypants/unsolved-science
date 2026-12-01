from fractions import Fraction
from math import sqrt

# Each pair is (leaders exhibiting the coded behavior, leaders observed).
# Rows are pandemic settings. Columns are women and men.
positive = (((666, 900), (26, 100)), ((74, 100), (234, 900)))
reversed_sign = (((730, 900), (90, 100)), ((10, 100), (170, 900)))

def pooled(table):
    return tuple(tuple(sum(row[group][i] for row in table) for i in (0, 1))
                 for group in (0, 1))

def setting_gaps(table):
    return tuple(Fraction(*women) - Fraction(*men) for women, men in table)

assert pooled(positive) == pooled(reversed_sign) == ((740, 1000), (260, 1000))
assert tuple(tuple(n for _, n in row) for row in positive) == tuple(
    tuple(n for _, n in row) for row in reversed_sign)
women, men = pooled(positive)
gap = Fraction(*women) - Fraction(*men)
null_rate = (women[0] + men[0]) / (women[1] + men[1])
z = float(gap) / sqrt(null_rate * (1 - null_rate) * (1 / women[1] + 1 / men[1]))
assert gap == Fraction(12, 25)
print(f'Both tables: pooled gender gap {100 * float(gap):+.2f} pp, pooled z = {z:.2f}')
for label, table, expected in (
    ('Positive within both settings', positive, Fraction(12, 25)),
    ('Negative within both settings', reversed_sign, Fraction(-4, 45)),
):
    gaps = setting_gaps(table)
    assert gaps == (expected, expected)
    standardized = sum(gaps) / len(gaps)
    print(f'{label}: setting gaps {100 * float(gaps[0]):+.2f} and '
          f'{100 * float(gaps[1]):+.2f} pp, equal-weight gap '
          f'{100 * float(standardized):+.2f} pp')
