from fractions import Fraction as Q

# Two resolved velocity bins. Grant the estimator exact velocities normal
# to a 1 km^2 counting plane, so velocity uncertainty is not needed.
speed_kmh = tuple(Q(v) * Q(18, 5) for v in (8, 12))
density_a = (20, 30)  # birds per km^3
sigma_a = Q(1, 100)  # mean radar cross-section per bird, in m^2
factor = 4
density_b = tuple(factor * n for n in density_a)
sigma_b = sigma_a / factor
area_km2 = 1

def spectrum(density, sigma):
    # Calibrated, incoherently averaged backscatter per velocity bin.
    return tuple(n * sigma for n in density)

def flux(density):
    return area_km2 * sum(n * v for n, v in zip(density, speed_kmh))

obs_a = spectrum(density_a, sigma_a)
obs_b = spectrum(density_b, sigma_b)
a, b = flux(density_a), flux(density_b)
assert obs_a == obs_b and b == factor * a

# An inverse calibrated to world A returns the same estimate in both worlds.
def fixed_calibration_estimate(obs):
    return flux(tuple(power / sigma_a for power in obs))

def relative_error(estimate, truth):
    return abs(estimate - truth) / truth

estimate = fixed_calibration_estimate(obs_a)
assert estimate == fixed_calibration_estimate(obs_b)
err_a, err_b = relative_error(estimate, a), relative_error(estimate, b)
assert (err_a, err_b) == (0, Q(3, 4))

# Identical input forces a common prediction. At relative error r < 1,
# the two permissible intervals cannot meet unless a*(1+r) >= b*(1-r).
bound = (b - a) / (a + b)
optimum = 2 * a * b / (a + b)
assert a * (1 + bound) == b * (1 - bound) == optimum
assert relative_error(optimum, a) == relative_error(optimum, b) == Q(3, 5)

print('Velocity-bin centers (km/h):', tuple(float(v) for v in speed_kmh))
print('Identical bin backscatter (m^2/km^3):', tuple(str(x) for x in obs_a))
print(f'True count flux: world A = {a}, world B = {b} birds/hour')
print(f'Fixed-calibration errors: world A = {err_a:.0%}, world B = {err_b:.0%}')
print(f'Best possible worst-case relative error from these observations: {bound:.0%}')
