from math import cos, exp, pi, sqrt
from random import Random


def field(diffusivity, modes, time):
    dx, dy = diffusivity
    terms = [(kx, ky, amplitude * exp(-time * (dx * kx * kx + dy * ky * ky)), phase)
             for kx, ky, amplitude, phase in modes]
    grid = [2 * pi * i / 24 for i in range(24)]
    return [sum(a * cos(kx * x + ky * y + phase) for kx, ky, a, phase in terms)
            for x in grid for y in grid]


def relative_l2(predicted, target):
    return sqrt(sum((p - t) ** 2 for p, t in zip(predicted, target))
                / sum(t * t for t in target))


rng = Random(20454)
public_modes = [(k, k, rng.uniform(0.5, 1.5), rng.uniform(0, 2 * pi))
                for k in (1, 2, 3)]
holdout_modes = [(1, 0, 1.0, 0.0)]
time = 0.5
truth = (1.0, 1.0)
baseline = (1.0, 1.2)
candidate = (0.1, 1.9)

public_target = field(truth, public_modes, time)
holdout_target = field(truth, holdout_modes, time)
public_baseline = relative_l2(field(baseline, public_modes, time), public_target)
public_candidate = relative_l2(field(candidate, public_modes, time), public_target)
holdout_baseline = relative_l2(field(baseline, holdout_modes, time), holdout_target)
holdout_candidate = relative_l2(field(candidate, holdout_modes, time), holdout_target)

print('Exact periodic heat equation on a 24 by 24 sampling grid')
print(f'True diffusivities: {truth}; candidate: {candidate}')
print(f'Fixed-seed public relative L2: baseline={public_baseline:.9f}, candidate={public_candidate:.9f}')
print(f'Independent x-direction relative L2: baseline={holdout_baseline:.9f}, candidate={holdout_candidate:.9f}')
print('Public diagonal wavevectors constrain only Dx + Dy, regardless of phase or amplitude.')
assert public_candidate < 1e-12 and public_baseline > 0.09
assert holdout_baseline < 1e-12 and holdout_candidate > 0.56
assert abs(holdout_candidate - (exp(0.45) - 1)) < 1e-12
