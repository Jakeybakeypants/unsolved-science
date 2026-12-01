from math import fsum, isclose

# Idealized one-sided iron dissolution on a plate divided into equal patches.
patch_count = 100
patch_area_cm2 = 1.0
density_g_cm3 = 7.87
plate_thickness_um = 1000.0
penetration_limit_um = 500.0
iron_molar_mass = 55.845
faraday = 96485.33212
uniform_rates = [0.08] * patch_count
localized_rates = [8.0] + [0.0] * (patch_count - 1)


def observables(rates_um_h, hours):
    depths = [rate * hours for rate in rates_um_h]
    assert all(0.0 <= depth < plate_thickness_um for depth in depths)
    volume_cm3 = fsum(depths) * 1e-4 * patch_area_cm2
    mass_g = density_g_cm3 * volume_cm3
    mass_rate_g_s = density_g_cm3 * patch_area_cm2 * 1e-4 * fsum(rates_um_h) / 3600.0
    # Fe to Fe(II), with unit Faradaic efficiency for dissolution.
    current_a = 2.0 * faraday * mass_rate_g_s / iron_molar_mass
    return mass_g, current_a, max(depths)


assert fsum(uniform_rates) == fsum(localized_rates)
for hours in range(101):
    u = observables(uniform_rates, hours)
    p = observables(localized_rates, hours)
    assert isclose(u[0], p[0], rel_tol=1e-12)
    assert isclose(u[1], p[1], rel_tol=1e-12)

assert u[2] < penetration_limit_um < p[2]
assert isclose(p[2] / u[2], 100.0)
print('Identical bulk observables at all 101 sampled times; equal rate sums imply equality throughout the interval.')
print(f'At 100 h: mass loss = {u[0]:.4f} g each; dissolution current = {u[1] * 1000:.3f} mA each.')
print(f'At 100 h: maximum penetration = {u[2]:.0f} um uniform versus {p[2]:.0f} um localized ({p[2] / u[2]:.0f}x).')
print(f'Against an illustrative {penetration_limit_um:.0f} um limit: uniform passes; localized fails.')
