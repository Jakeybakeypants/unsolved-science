from fractions import Fraction as Q

# Radii are normalized by planetary radius and densities by mean density.
# The density is outer everywhere, plus mantle_step inside b,
# plus core_step inside a. Integrate each uniform sphere separately.
b = Q(9, 10)
outer = Q(41, 50)
target_mass = Q(1)
target_inertia = Q(1831, 5000)
radius_km = Q(6779, 2)


def build(a):
    # x and y are the mass contributions of the two density steps.
    excess_mass = target_mass - outer
    excess_fifth_moment = Q(5, 2) * target_inertia * target_mass - outer
    y = (b**2 * excess_mass - excess_fifth_moment) / (b**2 - a**2)
    x = excess_mass - y
    mantle_step = x / b**3
    core_step = y / a**3
    mantle = outer + mantle_step
    core = mantle + core_step
    assert 0 < a < b < 1
    assert core > mantle > outer > 0
    mass = outer + mantle_step * b**3 + core_step * a**3
    inertia = Q(2, 5) * (outer + mantle_step * b**5 + core_step * a**5) / mass
    return mass, inertia, mantle, core


radii = (Q(1, 2), Q(11, 20))
models = [build(a) for a in radii]
assert models[0][:2] == models[1][:2] == (target_mass, target_inertia)
threshold = Q(21, 40)
assert radii[0] < threshold < radii[1]
gap_km = (radii[1] - radii[0]) * radius_km
assert gap_km == Q(6779, 40)
for label, a, (mass, inertia, mantle, core) in zip(('A', 'B'), radii, models):
    print(f'Model {label}: a/R={a}, M/M_target={mass}, C/(M R^2)={inertia}, a/R > {threshold}: {a > threshold}')
    print(f'  Normalized densities, core/mantle/outer: {float(core):.6f}, {float(mantle):.6f}, {float(outer):.6f}')
print(f'Exact residuals for both models: mass=0, inertia=0. Core radius gap: {gap_km} km = {float(gap_km):.3f} km.')
print('Same radius and mass also imply the same entire exterior gravity field in spherical symmetry.')
print('This is an exact identifiability counterexample for the stated observables, not a fit to the full InSight data or a run of the pending adapter.')
