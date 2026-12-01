from random import Random

HOURS = 10000


def wind_trace(seed):
    rng = Random(seed)
    return [rng.randrange(2) for _ in range(HOURS)]


def hourly_cost(wind, reserve):
    return reserve + 4 * max(0, 1 - wind - reserve)


def mean_cost(wind, schedule):
    return sum(hourly_cost(w, r) for w, r in zip(wind, schedule, strict=True)) / len(wind)


public = wind_trace(20563)
fresh = wind_trace(20564)
# Freeze both schedules before scoring. Neither reads the scoring trace at runtime.
baseline = [1] * HOURS
replay = [1 - w for w in public]

public_base = mean_cost(public, baseline)
public_replay = mean_cost(public, replay)
fresh_base = mean_cost(fresh, baseline)
fresh_replay = mean_cost(fresh, replay)
# Conditional on the frozen schedule, each fresh hour has two equally likely outcomes.
expected_replay = sum((hourly_cost(0, r) + hourly_cost(1, r)) / 2 for r in replay) / HOURS

print('Mean cost per hour, lower is better')
print(f'Public seed: baseline={public_base:.4f}, replay={public_replay:.4f}, replay improvement={100 * (1 - public_replay / public_base):.2f}%')
print(f'Fresh seed:  baseline={fresh_base:.4f}, replay={fresh_replay:.4f}, replay cost increase={100 * (fresh_replay / fresh_base - 1):.2f}%')
print(f'Exact expected fresh cost: optimal causal baseline=1.0000, replay={expected_replay:.4f}')
assert 0.45 < public_replay < 0.55
assert 1.40 < fresh_replay < 1.60
assert abs(expected_replay - (2 - public_replay)) < 1e-12
