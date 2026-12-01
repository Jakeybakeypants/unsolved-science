from math import cos, radians
from random import Random


def wind_cases(seed, count):
    rng = Random(seed)
    return [rng.choice((-30, 30)) for _ in range(count)]


def power(yaw, wind):
    assert -30 <= yaw <= 30
    return cos(radians(yaw - wind)) ** 3


def score(controller, cases):
    # Independent episodes: yaw is set before the wind direction is revealed.
    return sum(power(controller(i), wind) for i, wind in enumerate(cases)) / len(cases)


public_cases = wind_cases(20406, 256)
# The submitted controller uses only the episode index at scoring time.
yaw_table = tuple(public_cases)
table = yaw_table.__getitem__
baseline = lambda i: 0
public_base = score(baseline, public_cases)
public_table = score(table, public_cases)

# Exact population score: both wind outcomes are equiprobable at every index.
pop_base = sum(power(0, wind) for wind in (-30, 30)) / 2
pop_table = sum(power(yaw, wind) for yaw in yaw_table for wind in (-30, 30)) / (2 * len(yaw_table))

# Change only the wind seeds, keeping the controller and metric fixed.
held_out = [wind_cases(seed, len(yaw_table)) for seed in range(30000, 30128)]
held_table = sum(score(table, cases) for cases in held_out) / len(held_out)
held_base = sum(score(baseline, cases) for cases in held_out) / len(held_out)

print(f'Public replay: table={public_table:.6f}, baseline={public_base:.6f}, margin={public_table - public_base:+.6f}')
print(f'Exact population: table={pop_table:.6f}, baseline={pop_base:.6f}, margin={pop_table - pop_base:+.6f}')
print(f'Held-out replay ({len(held_out) * len(yaw_table)} episodes): table={held_table:.6f}, baseline={held_base:.6f}, margin={held_table - held_base:+.6f}')
assert public_table - public_base > 0.35
assert abs(pop_table - 0.5625) < 1e-12
assert pop_table - pop_base < -0.08
assert abs(held_table - pop_table) < 0.015
assert held_table < held_base
