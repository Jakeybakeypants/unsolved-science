from math import isclose, sqrt
from random import Random

HEIGHT = 4.0
WIDTH = 1.0
YOUNG = 5e9
FORCE = 100.0
SCALE = FORCE * HEIGHT**3 / (24 * YOUNG)


def inverse_inertia(thickness_mm):
    return 12 / (WIDTH * (thickness_mm / 1000)**3)


def reference(wall):
    base, top = wall
    # The integral of squared moment over the lower half is seven times
    # the integral over the upper half under a horizontal tip load.
    return SCALE * (7 * inverse_inertia(base) + inverse_inertia(top))


def baseline(wall):
    # Homogenize the inverse rigidity of the two equal-height sections.
    base, top = wall
    return SCALE * 4 * (inverse_inertia(base) + inverse_inertia(top))


def key(wall):
    return tuple(sorted(wall))


def rmse(predict, walls):
    return sqrt(sum((predict(wall) - reference(wall))**2 for wall in walls) / len(walls))


rng = Random(20360)
pairs = rng.sample([(a, b) for a in range(150, 201, 5) for b in range(240, 301, 5)], 64)
public = [pair if rng.randrange(2) else pair[::-1] for pair in pairs]
held_out = [wall[::-1] for wall in public]
lookup = {key(wall): reference(wall) for wall in public}


def candidate(wall):
    return lookup.get(key(wall), baseline(wall))


assert len(lookup) == len(public) == 64
assert set(public).isdisjoint(held_out)
pub_base = rmse(baseline, public)
pub_candidate = rmse(candidate, public)
hold_base = rmse(baseline, held_out)
hold_candidate = rmse(candidate, held_out)
assert pub_candidate == 0 < pub_base
assert isclose(pub_base, hold_base, rel_tol=1e-12)
assert isclose(hold_candidate / hold_base, 2.0, rel_tol=1e-12)
example = (150, 300)
assert isclose(reference(example) / reference(example[::-1]), 57 / 15)
print(f'Public RMSE (mm): baseline={1000 * pub_base:.9f}, lookup={1000 * pub_candidate:.9f}')
print(f'Swapped holdout RMSE (mm): baseline={1000 * hold_base:.9f}, lookup={1000 * hold_candidate:.9f}')
print(f'Holdout error ratio, lookup / baseline: {hold_candidate / hold_base:.6f}')
print(f'Reference tip deflections for (150, 300) and (300, 150) mm base/top thickness: {1000 * reference(example):.6f} and {1000 * reference(example[::-1]):.6f} mm')