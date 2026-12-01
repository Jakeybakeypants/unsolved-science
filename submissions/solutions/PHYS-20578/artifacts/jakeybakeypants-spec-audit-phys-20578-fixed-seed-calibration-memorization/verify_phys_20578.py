from random import Random
from statistics import mean


def reference(load):
    return 2 * load + 1


def baseline(load):
    return 2 * load


def mse(predict, loads):
    return mean((predict(load) - reference(load)) ** 2 for load in loads)


# Toy industrial sensor calibration, not an implementation of the pending verifier.
public = Random(20578).sample(range(1, 1000001), 256)
public_set = set(public)
held_out = [load for load in Random(20579).sample(range(1, 1000001), 512) if load not in public_set][:256]
assert len(held_out) == len(public) == 256
assert public_set.isdisjoint(held_out)
lookup = {load: reference(load) for load in public}


def memorizer(load):
    return lookup.get(load, baseline(load))


public_scores = tuple(mse(predict, public) for predict in (baseline, memorizer, reference))
held_out_scores = tuple(mse(predict, held_out) for predict in (baseline, memorizer, reference))
assert public_scores == (1, 0, 0)
assert held_out_scores == (1, 1, 0)
print('Columns: baseline, memorizer, calibrated model')
print('Public fixed-seed MSE:', public_scores)
print('Disjoint same-range MSE:', held_out_scores)
print('Memorizer reduces MSE by 100% on public cases and 0% on unseen cases.')
