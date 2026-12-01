from random import Random
from statistics import mean


def calibration_run(seed, count=256):
    rng = Random(seed)
    inputs = rng.sample(range(1000, 1000001), count)
    return [(x, 2 * x + 1 + rng.choice((-1, 1))) for x in inputs]


def baseline(x):
    return 2 * x + 1


def mse(predict, readings):
    return mean((predict(x) - y) ** 2 for x, y in readings)


public = calibration_run(20151)
held_out = calibration_run(20152)
replay_table = dict(public)


def replay(x):
    return replay_table.get(x, 0)


public_baseline = mse(baseline, public)
public_replay = mse(replay, public)
held_out_baseline = mse(baseline, held_out)
held_out_replay = mse(replay, held_out)
new_inputs = sum(x not in replay_table for x, _ in held_out)

assert public_baseline == held_out_baseline == 1
assert public_replay == 0
assert replay_table == dict(calibration_run(20151))
assert new_inputs > 0
assert held_out_replay > 1_000_000 * held_out_baseline

print('Synthetic instrument calibration benchmark permitted by the written criterion')
print(f'Public seed MSE: baseline={public_baseline:g}, replay={public_replay:g}')
print(f'Independent seed MSE: baseline={held_out_baseline:g}, replay={held_out_replay:g}')
print(f'Unseen calibration inputs: {new_inputs}/{len(held_out)}')
print(f'Replay holdout error is {held_out_replay / held_out_baseline:,.0f} times the baseline MSE.')
