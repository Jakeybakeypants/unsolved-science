from fractions import Fraction
from math import erfc, sqrt

# Each arm has 10,000 patients. Recorded events are true events that
# were detected and documented. There are no false positives.
n = 10_000
control = (1000, 400)  # true events, recorded events
worlds = {'benefit': (800, 600), 'harm': (1200, 600)}

def observed_table(treatment):
    return tuple((recorded, n - recorded) for _, recorded in (control, treatment))

def true_effect(treatment):
    return Fraction(treatment[0] - control[0], n)

assert observed_table(worlds['benefit']) == observed_table(worlds['harm'])
assert true_effect(worlds['benefit']) == -true_effect(worlds['harm']) == Fraction(-1, 50)
print('Identical recorded outcome counts (event, no event), control then treatment:')
print(observed_table(worlds['benefit']))
p0 = control[1] / n
p1 = worlds['benefit'][1] / n
pooled = (p0 + p1) / 2
z = (p1 - p0) / sqrt(pooled * (1 - pooled) * (2 / n))
print(f'Both worlds: recorded risk {p0:.1%} -> {p1:.1%}; two-sided score-test p = {erfc(abs(z) / sqrt(2)):.3g}')
for name, treatment in worlds.items():
    s0 = Fraction(control[1], control[0])
    s1 = Fraction(treatment[1], treatment[0])
    assert 0 < s0 < s1 <= 1
    print(f'{name}: detection {float(s0):.0%} -> {float(s1):.0%}; true risk {control[0] / n:.1%} -> {treatment[0] / n:.1%}; true risk difference {100 * float(true_effect(treatment)):+.1f} percentage points')
