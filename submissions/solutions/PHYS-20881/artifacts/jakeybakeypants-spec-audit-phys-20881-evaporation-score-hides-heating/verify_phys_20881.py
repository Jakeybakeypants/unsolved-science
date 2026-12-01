from math import pi, sqrt

# Spherical water droplet with constant properties and linearized vapor driving force.
# This tests an admissible scoring rule under the catalog text, not a deployed adapter.
rho, cp, latent = 1000.0, 4180.0, 2.4e6
k, diffusivity = 0.026, 2.5e-5
ambient, wet_bulb, r0 = 330.0, 300.0, 5e-4
vapor_gap = k * (ambient - wet_bulb) / (latent * diffusivity)
vapor_slope = 0.0015
slope = 2 * diffusivity * vapor_gap / rho
lifetime = r0**2 / slope


def reference(t):
    return r0**2 - slope * t, wet_bulb


def candidate(t):
    return r0**2 - slope * t, wet_bulb + 30.0 * t / lifetime


def example_baseline(t):
    return r0**2 - 0.9 * slope * t, wet_bulb


def score(model):
    times = [0.75 * lifetime * i / 100 for i in range(101)]
    return max(abs(model(t)[0] - reference(t)[0]) / r0**2 for t in times)


def residuals(t, model, temperature_rate):
    r2, temperature = model(t)
    radius = sqrt(r2)
    mass = 4 * pi * rho * radius**3 / 3
    # Both submitted radius histories have derivative d(R squared)/dt = -slope.
    observed_evaporation = 2 * pi * rho * radius * slope
    required_evaporation = 4 * pi * radius * diffusivity * (
        vapor_gap + vapor_slope * (temperature - wet_bulb)
    )
    heat_in = 4 * pi * radius * k * (ambient - temperature)
    latent_power = latent * observed_evaporation
    sensible_power = mass * cp * temperature_rate
    return (
        (required_evaporation - observed_evaporation) / observed_evaporation,
        (sensible_power + latent_power - heat_in) / latent_power,
    )


mid = 0.5 * lifetime
ref_mass, ref_energy = residuals(mid, reference, 0.0)
bad_mass, bad_energy = residuals(mid, candidate, 30.0 / lifetime)
temperature_error = abs(candidate(mid)[1] - reference(mid)[1])
print(f'Radius-squared score, lower is better: reference={score(reference):.6f}, candidate={score(candidate):.6f}, illustrative baseline={score(example_baseline):.6f}')
print(f'At half-life the candidate temperature error is {temperature_error:.1f} K')
print(f'Reference normalized mass and energy residuals: {ref_mass:.3e}, {ref_energy:.3e}')
print(f'Candidate mass-transfer discrepancy: {bad_mass:.1%} of radius-inferred evaporation')
print(f'Candidate energy imbalance: {bad_energy:.1%} of radius-inferred latent power')
assert candidate(0.0) == reference(0.0)
assert score(candidate) == score(reference) == 0.0 < score(example_baseline)
assert abs(ref_mass) < 1e-12 and abs(ref_energy) < 1e-12
assert temperature_error == 15.0 and bad_mass > 1.7 and bad_energy > 0.5
