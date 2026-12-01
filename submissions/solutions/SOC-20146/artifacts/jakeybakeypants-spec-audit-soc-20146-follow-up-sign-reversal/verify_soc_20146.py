from fractions import Fraction
from math import erfc, sqrt

# Synthetic randomized comparison. Rows are integrated care and usual care.
# Columns are observed successes, observed failures, and missing endpoints.
observed = ((360, 240, 400), (300, 300, 400))
a, b = observed
na, nb = sum(a), sum(b)
ra, rb = sum(a[:2]), sum(b[:2])
complete_case = Fraction(a[0], ra) - Fraction(b[0], rb)
pooled = (a[0] + b[0]) / (ra + rb)
z = float(complete_case) / sqrt(pooled * (1 - pooled) * (1 / ra + 1 / rb))
p = erfc(abs(z) / sqrt(2))


def full_cohort_gap(hidden_a, hidden_b):
    assert 0 <= hidden_a <= a[2] and 0 <= hidden_b <= b[2]
    return Fraction(a[0] + hidden_a, na) - Fraction(b[0] + hidden_b, nb)


def pp(value):
    return f'{100 * float(value):+.1f} percentage points'


positive = full_cohort_gap(240, 120)
negative = full_cohort_gap(80, 280)
lower = full_cohort_gap(0, b[2])
upper = full_cohort_gap(a[2], 0)
assert Fraction(ra, na) == Fraction(rb, nb) == Fraction(3, 5)
assert complete_case == Fraction(1, 10) and p < 0.001
assert positive == Fraction(18, 100) and negative == Fraction(-14, 100)
assert lower == Fraction(-34, 100) and upper == Fraction(46, 100)
print('Identical observed data in both worlds:', observed)
print(f'Follow-up: {ra / na:.0%} in each arm')
print(f'Complete-case difference: {pp(complete_case)}; nominal two-sided p={p:.6f}')
print(f'World A full-cohort difference: {pp(positive)}')
print(f'World B full-cohort difference: {pp(negative)}')
print(f'Sharp full-cohort bounds from observed counts: [{pp(lower)}, {pp(upper)}]')
