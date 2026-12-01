from math import cos, pi, sin


def stationary(t, side):
    return (0.0, 0.0, 0.1 * side)


def circulating(t, side):
    # One revolution per second in a vertical plane.
    phase = 2 * pi * t
    return (0.1 * side * sin(phase), 0.0, 0.1 * side * cos(phase))


def position_rmse(model, reference, times):
    squared_errors = [
        sum((a - b) ** 2 for a, b in zip(model(t, side), reference(t, side)))
        for t in times for side in (-1, 1)
    ]
    return (sum(squared_errors) / len(squared_errors)) ** 0.5


def exchanged_fraction(model, t):
    return sum(side * model(t, side)[2] < 0 for side in (-1, 1)) / 2


def biased_baseline(t, side):
    x, y, z = stationary(t, side)
    return (x + 0.01, y, z)


sample_times = range(11)
aliased_error = position_rmse(stationary, circulating, sample_times)
baseline_error = position_rmse(biased_baseline, circulating, sample_times)
half_period_error = position_rmse(stationary, circulating, [0.5])
true_exchange = exchanged_fraction(circulating, 0.5)
claimed_exchange = exchanged_fraction(stationary, 0.5)

assert aliased_error < 1e-12 and baseline_error > 0.009
assert abs(half_period_error - 0.2) < 1e-12
assert true_exchange == 1.0 and claimed_exchange == 0.0
print(f'Illustrative 1 Hz position RMSE: stationary {aliased_error:.3e} m, biased baseline {baseline_error:.3f} m')
print(f'At 0.5 s: position RMSE {half_period_error:.3f} m')
print(f'At 0.5 s: reference exchange {true_exchange:.0%}, stationary exchange {claimed_exchange:.0%}')
