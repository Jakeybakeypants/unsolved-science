from math import erfc, isclose, pi, sqrt


def pressure(x, t, transmissivity, storativity):
    diffusivity = transmissivity / storativity
    return erfc(x / (2 * sqrt(diffusivity * t)))


def cumulative_injection(t, transmissivity, storativity):
    diffusivity = transmissivity / storativity
    return 2 * transmissivity * sqrt(t / (pi * diffusivity))


def pressure_rmse(parameters, observations):
    return sqrt(sum((pressure(x, t, *parameters) - p) ** 2
                    for x, t, p in observations) / len(observations))


# Nondimensional semi-infinite diffusion with zero initial pressure,
# a unit pressure step at x=0, and pressure vanishing at infinity.
# Integrating the inward boundary flux gives cumulative injection.
reference = (1.0, 1.0)
candidate = (100.0, 100.0)
baseline = (0.5, 1.0)
observations = [(x, t, pressure(x, t, *reference))
                for x in (0.25, 1.0, 2.0, 4.0)
                for t in (0.25, 1.0, 4.0, 16.0)]
baseline_error = pressure_rmse(baseline, observations)
candidate_error = pressure_rmse(candidate, observations)
reference_volume = cumulative_injection(16.0, *reference)
candidate_volume = cumulative_injection(16.0, *candidate)
volume_ratio = candidate_volume / reference_volume
assert candidate_error == 0.0 and baseline_error > 0.05
assert isclose(volume_ratio, 100.0)
print(f'Illustrative pressure-only score on {len(observations)} observations')
print(f'Baseline pressure RMSE: {baseline_error:.6f}')
print(f'Candidate pressure RMSE: {candidate_error:.6f}')
print(f'Cumulative injection at t=16: reference {reference_volume:.6f}, candidate {candidate_volume:.6f}')
print(f'Candidate beats baseline on pressure with {volume_ratio:.0f}x the reference injection volume')
