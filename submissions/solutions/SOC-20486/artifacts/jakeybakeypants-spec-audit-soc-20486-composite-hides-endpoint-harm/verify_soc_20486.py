from fractions import Fraction
from math import erfc, sqrt

# Synthetic 1:1 randomized trial tables with 10,000 adolescents per arm.
# Cells: neither event, attempt only, nonsuicidal self-injury only, both.
# Both means the participant experienced both event types during follow-up.
control = (7800, 1000, 1000, 200)
benefit = (8200, 300, 1300, 200)
harm = (8200, 1300, 300, 200)


def pooled_records(cells):
    return bytes(cells[0]) + bytes([1]) * sum(cells[1:])


def risk_difference(treatment, indices):
    tr = sum(treatment[i] for i in indices)
    co = sum(control[i] for i in indices)
    nt, nc = sum(treatment), sum(control)
    pt, pc = Fraction(tr, nt), Fraction(co, nc)
    diff = pt - pc
    se = sqrt(float(pt * (1 - pt) / nt + pc * (1 - pc) / nc))
    return diff, float(diff) - 1.96 * se, float(diff) + 1.96 * se


assert sum(control) == sum(benefit) == sum(harm) == 10000
assert pooled_records(benefit) == pooled_records(harm)
pooled = risk_difference(benefit, (1, 2, 3))
assert pooled == risk_difference(harm, (1, 2, 3))
assert pooled[0] == Fraction(-4, 100) and pooled[2] < 0
p_null = (sum(pooled_records(control)) + sum(pooled_records(benefit))) / 20000
z = float(pooled[0]) / sqrt(p_null * (1 - p_null) * (1 / 10000 + 1 / 10000))
p_value = erfc(abs(z) / sqrt(2))
print('Identical participant-level composite records in both scenarios, with the control arm fixed.')
print(f'Both: composite risk 22% to 18%; RD {100 * pooled[0]:+.2f} pp; two-sided score-test p={p_value:.3g}')
for label, treatment, expected in [('A', benefit, Fraction(-7, 100)), ('B', harm, Fraction(3, 100))]:
    rd, lo, hi = risk_difference(treatment, (1, 3))
    assert rd == expected
    assert hi < 0 if label == 'A' else lo > 0
    print(f'Scenario {label}: suicide-attempt RD {100 * rd:+.2f} pp; illustrative 95% CI [{100 * lo:+.2f}, {100 * hi:+.2f}] pp')
