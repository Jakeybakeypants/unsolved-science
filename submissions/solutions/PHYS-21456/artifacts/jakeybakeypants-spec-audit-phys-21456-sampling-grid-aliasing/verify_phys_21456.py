from math import cos, fsum, pi


def position(k, frequency_multiplier):
    # k counts half-second steps. Reduce the phase exactly before taking cosine.
    return cos(pi * ((frequency_multiplier * k) % 8) / 4)


def baseline(k):
    return cos(pi * 0.2501 * k)


def scores(grid):
    baseline_errors = []
    candidate_errors = []
    for k in grid:
        target = position(k, 1)
        baseline_errors.append((baseline(k) - target) ** 2)
        candidate_errors.append((position(k, 5) - target) ** 2)
    return fsum(baseline_errors) / len(grid), fsum(candidate_errors) / len(grid)


integer_baseline, integer_candidate = scores(range(0, 128, 2))
half_baseline, half_candidate = scores(range(1, 128, 2))
omega = 2 * pi * 0.25
residual = abs(omega ** 2 - (5 * omega) ** 2)
assert integer_candidate == 0.0 < integer_baseline
assert 0 < half_baseline < 0.002
assert abs(half_candidate - 2.0) < 1e-12
assert residual > 59
print(f'Integer seconds: baseline MSE={integer_baseline:.9g}, candidate MSE={integer_candidate:.9g}; candidate wins')
print(f'Half-integer seconds: baseline MSE={half_baseline:.9g}, candidate MSE={half_candidate:.9g}; candidate loses')
print(f'Candidate residual in the target oscillator equation at t=0: {residual:.9g}')
print('The reference, baseline, candidate, metric, and sample count are unchanged; only the grid offset changes.')
