from fractions import Fraction
from random import Random


def make_cohort(transformed_by_group):
    rows = []
    for group, progressed, transformed in zip(range(2), (4, 16), transformed_by_group):
        assert 0 <= transformed <= progressed <= 20
        for index in range(20):
            rows.append((group, int(index < progressed), int(index < transformed)))
    Random(20755).shuffle(rows)
    return rows


def observed_rows(rows):
    return [(group, progressed) for group, progressed, transformed in rows]


def brier(rows, prediction):
    return sum((prediction[group] - outcome) ** 2 for group, outcome in rows) / len(rows)


def transformation_rates(rows):
    return tuple(
        Fraction(sum(transformed for group, _, transformed in rows if group == target), 20)
        for target in range(2)
    )


world_a = make_cohort((1, 14))
world_b = make_cohort((3, 1))
visible = observed_rows(world_a)
assert visible == observed_rows(world_b)
assert all(transformed <= progressed for _, progressed, transformed in world_a + world_b)

baseline = (Fraction(1, 2), Fraction(1, 2))
progression_predictor = (Fraction(1, 5), Fraction(4, 5))
baseline_loss = brier(visible, baseline)
predictor_loss = brier(visible, progression_predictor)
assert baseline_loss == Fraction(1, 4)
assert predictor_loss == Fraction(4, 25) < baseline_loss

rates_a = transformation_rates(world_a)
rates_b = transformation_rates(world_b)
assert rates_a[1] > rates_a[0] and rates_b[1] < rates_b[0]
error_lower_bound = abs(rates_a[1] - rates_b[1]) / 2
assert error_lower_bound == Fraction(13, 40)

print(f'Identical fixed-seed observable rows: {len(visible)}')
print(f'Progression Brier loss: baseline={baseline_loss:.2f}, candidate={predictor_loss:.2f}, improvement={baseline_loss - predictor_loss:.2f}')
for name, rates in [('A', rates_a), ('B', rates_b)]:
    print(f'World {name} transformation rates by group: {rates[0]:.0%}, {rates[1]:.0%}')
print('Transformation risk ordering reverses between the two worlds.')
print(f'Any estimate for group 1 based on the common observable data has error of at least {100 * error_lower_bound:.1f} percentage points in one world.')
