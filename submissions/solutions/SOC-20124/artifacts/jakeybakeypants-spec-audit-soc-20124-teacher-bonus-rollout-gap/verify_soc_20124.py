from itertools import combinations
from statistics import mean

BASE = (57, 59, 61, 63, 65, 67, 69, 71)
N = len(BASE)


def scores(treated, world):
    # Each teacher has an equally sized class. Outcomes are class means.
    # Within-school spillovers may depend on the share of eligible teachers.
    k = len(treated)
    spillover = 0 if world == 'A' else -3 * max(0, k - N // 2)
    return tuple(b + 8 * (i in treated) + spillover for i, b in enumerate(BASE))


no_bonus = frozenset()
full_rollout = frozenset(range(N))
half_assignments = [frozenset(c) for c in combinations(range(N), N // 2)]
trial_support = [no_bonus] + half_assignments
max_gap = max(abs(a - b) for treated in trial_support
              for a, b in zip(scores(treated, 'A'), scores(treated, 'B')))
assert max_gap == 0
print(f'Identical class-score vectors on all {len(trial_support)} supported assignments; max difference = {max_gap}')

for world in ('A', 'B'):
    half_mean = mean(mean(scores(treated, world)) for treated in half_assignments)
    control_mean = mean(scores(no_bonus, world))
    pilot_gain = half_mean - control_mean
    rollout_gain = mean(scores(full_rollout, world)) - control_mean
    assert pilot_gain == 4
    assert rollout_gain == {'A': 8, 'B': -4}[world]
    assert all(0 <= y <= 100 for treated in trial_support + [full_rollout]
               for y in scores(treated, world))
    print(f'World {world}: randomized half-coverage pilot vs no bonus = {pilot_gain:+g} points; full rollout vs no bonus = {rollout_gain:+g} points')

print('The same observable trial distribution supports opposite full-rollout effects.')
