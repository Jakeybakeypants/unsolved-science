from math import exp
from random import Random
from statistics import mean


def cases(seed):
    rng = Random(seed)
    return rng.sample(range(2000), 32)


def initial_mass(case):
    return 1.0 + case / 2000.0


def reference(case):
    return initial_mass(case) * exp(-0.5)


def baseline(case):
    return initial_mass(case) * exp(-0.4)


def mse(predict, test_cases):
    return mean((predict(case) - reference(case)) ** 2 for case in test_cases)


public_cases = cases(21178)
public_set = set(public_cases)
held_out_cases = [case for case in cases(21179) if case not in public_set]
replay_table = {case: reference(case) for case in public_cases}


def replay(case):
    return replay_table.get(case, 0.0)


assert set(held_out_cases).isdisjoint(public_set)
assert len(held_out_cases) >= 24
public_baseline = mse(baseline, public_cases)
public_replay = mse(replay, public_cases)
held_out_baseline = mse(baseline, held_out_cases)
held_out_replay = mse(replay, held_out_cases)
assert public_replay == 0.0 < public_baseline
assert held_out_replay > 90 * held_out_baseline
print('Synthetic geothermal tracer benchmark with mean squared outlet-mass error')
print(f'Public seed ({len(public_cases)} cases): baseline={public_baseline:.8f}, replay={public_replay:.8f}')
print(f'Disjoint test ({len(held_out_cases)} cases): baseline={held_out_baseline:.8f}, replay={held_out_replay:.8f}')
print(f'Replay has {held_out_replay / held_out_baseline:.2f} times the baseline error on unseen cases')
