from fractions import Fraction
from statistics import mean


def build_world(effect):
    rows = []
    for baseline in (40, 60):
        for assigned in (0, 1):
            for k in range(100):
                observed = baseline + 10 + 10 * assigned + (k % 5 - 2)
                y0 = observed - effect * assigned
                y1 = y0 + effect
                assert 0 <= y0 <= 100 and 0 <= y1 <= 100
                rows.append((baseline, assigned, y0, y1))
    return rows


def observed_rows(world):
    return [(b, a, (y0, y1)[a]) for b, a, y0, y1 in world]


def average_effect(world):
    return mean(y1 - y0 for b, a, y0, y1 in world)


benefit = build_world(10)
harm = build_world(-10)
records = observed_rows(benefit)
assert records == observed_rows(harm)
print(f'Identical student-level baseline, assignment, and posttest rows: {len(records)}')
for baseline in (40, 60):
    opbl = mean(y - b for b, a, y in records if b == baseline and a == 1)
    control = mean(y - b for b, a, y in records if b == baseline and a == 0)
    assert (opbl, control) == (20, 10)
    print(f'Baseline {baseline}: OPBL gain {opbl}; control gain {control}; matched contrast +{opbl - control}')

assert average_effect(benefit) == 10 and average_effect(harm) == -10
print(f'True average effects: benefit world {average_effect(benefit):+d}; harm world {average_effect(harm):+d}')

# With no assignment assumptions, set each unobserved potential score to a scale endpoint.
n = len(records)
lower = Fraction(sum(y - 100 if a else -y for b, a, y in records), n)
upper = Fraction(sum(y if a else 100 - y for b, a, y in records), n)
assert (lower, upper) == (-45, 55)
print(f'Sharp finite-sample effect bounds from the records and score scale alone: [{lower}, {upper}]')
