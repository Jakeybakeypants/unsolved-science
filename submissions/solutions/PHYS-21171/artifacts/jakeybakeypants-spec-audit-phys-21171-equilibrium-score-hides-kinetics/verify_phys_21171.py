from math import exp, isclose


def observables(k_on, k_off, lag):
    total = k_on + k_off
    p_bound = k_on / total
    p_bound_at_lag = p_bound + (1.0 - p_bound) * exp(-total * lag)
    return (1.0 - p_bound, p_bound), p_bound_at_lag, 1.0 / k_off


def total_variation(a, b):
    return 0.5 * sum(abs(x - y) for x, y in zip(a, b))


lag = 1.0
stationary, conditional, residence = observables(0.1, 0.9, lag)
fast_stationary, fast_conditional, fast_residence = observables(10.0, 90.0, lag)
toy_baseline = (0.88, 0.12)
baseline_loss = total_variation(toy_baseline, stationary)
fast_loss = total_variation(fast_stationary, stationary)
conditional_error = abs(conditional - fast_conditional)
residence_ratio = residence / fast_residence

assert isclose(stationary[1], 0.1)
assert fast_loss < 1e-14 and baseline_loss > 0.019
assert conditional_error > 0.33 and isclose(residence_ratio, 100.0)

print('Illustrative reversible pair model and toy baseline; no catalog verifier invoked.')
print(f'Stationary bound fraction: reference={stationary[1]:.6f}, candidate={fast_stationary[1]:.6f}')
print(f'Equilibrium TV loss: toy baseline={baseline_loss:.6f}, candidate={fast_loss:.6f}')
print(f'P(bound at t=1 | bound at t=0): reference={conditional:.6f}, candidate={fast_conditional:.6f}')
print(f'Absolute lagged probability error: {conditional_error:.6f}')
print(f'Mean bound residence time: reference={residence:.6f}, candidate={fast_residence:.6f}')
print(f'Reference-to-candidate residence time ratio: {residence_ratio:.1f}x')
