from math import exp, isclose, pi, sin, sqrt

# Idealized oxygen diffusion in a stationary silicon melt slab.
# Concentration is normalized by the imposed boundary concentration difference.
length = 0.01
amplitude = 0.25
diffusivities = (2e-8, 8e-8)
positions = [i / 100 for i in range(101)]
time = length**2 / (pi**2 * diffusivities[0])


def concentration(u, t, diffusivity):
    decay = exp(-pi**2 * diffusivity * t / length**2)
    return 1 - u + amplitude * sin(pi * u) * decay


def rmse(candidate, reference):
    return sqrt(sum((a - b)**2 for a, b in zip(candidate, reference)) / len(reference))


# Both models solve D times the second spatial derivative of c equals zero
# with c(0) = 1 and c(L) = 0, so the steady reference is independent of D.
reference = [1 - u for u in positions]
baseline = [c + 0.05 * sin(pi * u) for c, u in zip(reference, positions)]
baseline_error = rmse(baseline, reference)
print(f'Illustrative steady concentration benchmark: baseline RMSE = {baseline_error:.8f}')
for diffusivity in diffusivities:
    gradient = -1 / length
    steady = [1 + gradient * (u * length) for u in positions]
    error = rmse(steady, reference)
    flux_per_concentration_difference = -diffusivity * gradient
    print(f'D = {diffusivity:.2e} m^2/s: steady RMSE = {error:.3e}, flux per unit boundary concentration difference = {flux_per_concentration_difference:.2e} m/s')
    assert error < 1e-14 and error < baseline_error

flux_ratio = diffusivities[1] / diffusivities[0]
slow, fast = [concentration(0.5, time, d) for d in diffusivities]
gap = abs(slow - fast)
print(f'Steady oxygen flux ratio = {flux_ratio:.1f}')
print(f'At t = {time:.3f} s, midpoint concentrations = {slow:.8f} and {fast:.8f}; gap = {gap:.8f}')
print(f'Any single transient prediction based only on the shared steady profile has worst-case absolute error at least {gap / 2:.8f}.')
assert isclose(flux_ratio, 4.0) and gap > 0.087
