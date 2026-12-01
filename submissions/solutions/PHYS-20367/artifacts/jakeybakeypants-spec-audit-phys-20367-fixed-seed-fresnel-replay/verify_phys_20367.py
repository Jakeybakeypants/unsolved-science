from random import Random
from math import fsum


def cases(seed):
    rng = Random(seed)
    return [1.5 + 2.0 * rng.random() for _ in range(128)]


def reference(n):
    # Normal incidence from vacuum onto a lossless nonmagnetic half-space.
    # R and T are power flux fractions, not field amplitude ratios.
    r = (1.0 - n) / (1.0 + n)
    t = 2.0 / (1.0 + n)
    return r * r, n * t * t


def baseline(n):
    return reference(round(n, 1))


public = cases(20367)
held_out = cases(88341)
assert len(set(public)) == len(public)
assert set(public).isdisjoint(held_out)
replay_table = {n: reference(n) for n in public}


def replay(n):
    # No Maxwell solver or Fresnel calculation is called at scoring time.
    return replay_table.get(n, (0.0, 1.0))


def score(predict, inputs):
    errors = []
    for n in inputs:
        r, t = predict(n)
        r_ref, t_ref = reference(n)
        errors.append((abs(r - r_ref) + abs(t - t_ref)) / 2.0)
    return fsum(errors) / len(errors), min(errors)


public_baseline, _ = score(baseline, public)
public_replay, _ = score(replay, public)
held_baseline, _ = score(baseline, held_out)
held_replay, held_min = score(replay, held_out)
print('Illustrative CEM test of the written criterion, not a deployed adapter')
print(f'{len(public)} fixed public cases; {len(held_out)} disjoint cases from the same distribution')
print(f'Public mean absolute flux error: baseline={public_baseline:.9f}, replay={public_replay:.9f}')
print(f'Held-out mean absolute flux error: baseline={held_baseline:.9f}, replay={held_replay:.9f}')
print(f'Held-out minimum replay error per case: {held_min:.9f}')
print(f'Held-out replay error divided by baseline error: {held_replay / held_baseline:.2f}')
assert public_replay == 0.0 < public_baseline
assert held_min > 0.039 and 0.0 < held_baseline < 0.008
assert all(sum(replay(n)) == 1.0 for n in held_out)
