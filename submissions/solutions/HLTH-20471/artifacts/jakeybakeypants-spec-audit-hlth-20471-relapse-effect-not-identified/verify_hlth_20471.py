from fractions import Fraction


def make_world(missing_treated, missing_control):
    control = [(0, int(i < 40), int(i < missing_treated)) for i in range(100)]
    treated = [(1, int(i < missing_control), int(i < 20)) for i in range(100)]
    return control + treated


def observed(world):
    return [(a, (y0, y1)[a]) for a, y0, y1 in world]


def risk_difference(world):
    return Fraction(sum(y1 - y0 for a, y0, y1 in world), len(world))


def brier(rows, predictions):
    return Fraction(sum((predictions[a] - 10 * y) ** 2 for a, y in rows), 100 * len(rows))


benefit = make_world(missing_treated=10, missing_control=70)
harm = make_world(missing_treated=90, missing_control=10)
rows = observed(benefit)
assert rows == observed(harm)

candidate = brier(rows, (4, 2))
baseline = brier(rows, (3, 3))
assert candidate == Fraction(1, 5)
assert baseline == Fraction(21, 100)
assert candidate < baseline
assert risk_difference(benefit) == Fraction(-2, 5)
assert risk_difference(harm) == Fraction(3, 10)

print(f'Identical observed records in both worlds: {len(rows)}')
print('Observed relapse risk: 40% under control and 20% under treatment')
print(f'Brier score in either world: candidate {float(candidate):.3f}, baseline {float(baseline):.3f} (lower is better)')
for name, world in [('Benefit', benefit), ('Harm', harm)]:
    risk0 = Fraction(sum(y0 for a, y0, y1 in world), len(world))
    risk1 = Fraction(sum(y1 for a, y0, y1 in world), len(world))
    print(f'{name} world: risk if all receive control {float(risk0):.1%}, risk if all receive treatment {float(risk1):.1%}, treatment effect {100 * float(risk_difference(world)):+.0f} percentage points')
