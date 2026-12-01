from fractions import Fraction
from math import sqrt

# Exact synthetic population counts at a common adult endpoint.
# Keys are (assigned arm, endpoint observed, height in cm).
observed = {(arm, True, height): 6 for arm in (0, 1) for height in (168, 176)}
common = observed | {(0, False, 168): 2, (0, False, 176): 2}
worlds = {
    'height reduction': common | {(1, False, 168): 4},
    'height increase': common | {(1, False, 176): 4},
}


def arm_mean(counts, arm):
    rows = [(height, count) for (assigned, _, height), count in counts.items() if assigned == arm]
    return Fraction(sum(height * count for height, count in rows), sum(count for _, count in rows))


def visible_data(counts):
    visible = {}
    for (arm, measured, height), count in counts.items():
        key = (arm, height if measured else None)
        visible[key] = visible.get(key, 0) + count
    return visible


def observed_mse(visible, prediction):
    rows = [(height, count) for (_, height), count in visible.items() if height is not None]
    return Fraction(sum(count * (height - prediction) ** 2 for height, count in rows), sum(count for _, count in rows))


visible_worlds = [visible_data(counts) for counts in worlds.values()]
assert visible_worlds[0] == visible_worlds[1]
visible = visible_worlds[0]
observed_difference = arm_mean(observed, 1) - arm_mean(observed, 0)
assert observed_difference == 0
print('Identical visible counts in each arm: 6 at 168 cm, 6 at 176 cm, 4 missing')
print(f'Completion per arm: 75%; observed mean difference: {observed_difference} cm')

baseline_mse = observed_mse(visible, 170)
candidate_mse = observed_mse(visible, 172)
assert candidate_mse == 16 and baseline_mse == 20
print(f'Illustrative observed-height RMSE in both worlds: baseline {sqrt(baseline_mse):.3f} cm, candidate {sqrt(candidate_mse):.3f} cm')
print(f'Illustrative MSE improvement: {float(1 - candidate_mse / baseline_mse):.0%}')

for (label, counts), expected in zip(worlds.items(), (-1, 1)):
    control_mean = arm_mean(counts, 0)
    treated_mean = arm_mean(counts, 1)
    effect = treated_mean - control_mean
    assert effect == expected
    print(f'{label}: full control mean {float(control_mean):.1f} cm, full treated mean {float(treated_mean):.1f} cm, effect {float(effect):+.1f} cm')
