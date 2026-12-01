from random import Random

# Synthetic CDIO assessment: (training assignment, observed rubric pass).
# Use disjoint learner records with the same cohort proportions in each split.
rows = [(0, 0)] * 75 + [(0, 1)] * 25 + [(1, 0)] * 25 + [(1, 1)] * 75
train, test = rows.copy(), rows.copy()
rng = Random(20701)
rng.shuffle(train)
rng.shuffle(test)


def mean(values):
    values = list(values)
    return sum(values) / len(values)


def brier(records, predict):
    return mean((predict(a) - y) ** 2 for a, y in records)


baseline = mean(y for a, y in train)
by_assignment = {group: mean(y for a, y in train if a == group) for group in (0, 1)}
baseline_loss = brier(test, lambda a: baseline)
candidate_loss = brier(test, by_assignment.get)
assert baseline_loss == 0.25 and candidate_loss == 0.1875
print(f'Synthetic held-out Brier loss: {baseline_loss:.4f} baseline vs {candidate_loss:.4f} candidate')
print(f'Relative loss reduction: {1 - candidate_loss / baseline_loss:.0%}')
print(f'Observed pass-rate contrast: {by_assignment[1] - by_assignment[0]:+.0%} (percentage-point difference)')

# Each world fills only the unobserved outcome under the other assignment.
# Triples are (assignment, outcome without training, outcome with training).
worlds = {
    'beneficial': [(a, y if a == 0 else 0, y if a == 1 else 1) for a, y in test],
    'harmful': [(a, y if a == 0 else 1, y if a == 1 else 0) for a, y in test],
}
effects = {}
for name, world in worlds.items():
    observed = [(a, y1 if a else y0) for a, y0, y1 in world]
    assert observed == test
    assert brier(observed, by_assignment.get) == candidate_loss
    effect = mean(y1 - y0 for a, y0, y1 in world)
    effects[name] = effect
    print(f'{name}: identical observed records and benchmark score; true average effect {100 * effect:+.0f} percentage points')
assert effects == {'beneficial': 0.75, 'harmful': -0.25}
