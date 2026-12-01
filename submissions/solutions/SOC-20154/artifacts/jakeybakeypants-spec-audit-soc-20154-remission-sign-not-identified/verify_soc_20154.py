from fractions import Fraction
from math import erfc, sqrt

# Synthetic randomized evaluation of integrated depression care versus usual care.
# Each row contains observed remissions, observed nonremissions, and the
# corresponding two counts among participants whose outcomes are missing.
benefit = ((420, 280, 285, 15), (280, 420, 15, 285))
harm = ((420, 280, 15, 285), (280, 420, 285, 15))


def observed(world):
    return tuple((a, b, c + d) for a, b, c, d in world)


def full_risk_difference(world):
    integrated, usual = [Fraction(a + c, a + b + c + d) for a, b, c, d in world]
    return integrated - usual


def bounds(row):
    a, b, missing = row
    n = a + b + missing
    return Fraction(a, n), Fraction(a + missing, n)


def pp(x):
    return f'{100 * float(x):+.1f} pp'


table = observed(benefit)
assert table == observed(harm)
(a, b, m), (c, d, k) = table
complete_case = Fraction(a, a + b) - Fraction(c, c + d)
pooled = (a + c) / (a + b + c + d)
se = sqrt(pooled * (1 - pooled) * (1 / (a + b) + 1 / (c + d)))
naive_p = erfc(abs(float(complete_case)) / (sqrt(2) * se))
lo_i, hi_i = bounds(table[0])
lo_u, hi_u = bounds(table[1])
lower, upper = lo_i - hi_u, hi_i - lo_u
positive = full_risk_difference(benefit)
negative = full_risk_difference(harm)
assert complete_case == Fraction(1, 5)
assert lower == Fraction(-16, 100) and upper == Fraction(44, 100)
assert lower < negative == Fraction(-13, 100) < 0 < positive == Fraction(41, 100) < upper
print('Identical observed counts (remission, nonremission, missing):', table)
print(f'Follow-up: {(a + b) / (a + b + m):.0%} integrated, {(c + d) / (c + d + k):.0%} usual care')
print(f'Complete-case contrast: {pp(complete_case)}; naive two-sided p = {naive_p:.3g}')
print(f'Compatible full-cohort contrasts: benefit {pp(positive)}, harm {pp(negative)}')
print(f'Sharp full-cohort bounds without missingness restrictions: [{pp(lower)}, {pp(upper)}]')
