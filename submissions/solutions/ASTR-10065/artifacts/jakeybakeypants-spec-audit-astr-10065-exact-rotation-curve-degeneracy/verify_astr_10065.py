from fractions import Fraction

# Use units with G = M_b = a_0 = 1 and compare the exterior r >= 1.
# Newtonian model: a point baryonic mass plus a spherical halo with
# M_h(<r) = r - 1, giving g_N = (1 + r - 1) / r**2 = 1 / r.
# Modified model: the same point baryonic mass and zero halo mass.
# The idealized spherical law g_M**2 / a_0 = G * M_b / r**2
# has positive solution g_M = 1 / r throughout the exterior.

radii = [Fraction(1) + Fraction(i, 37) for i in range(513)]
rotation_residuals = []
modified_law_residuals = []

for radius in radii:
    halo_mass = radius - 1
    g_newton = (1 + halo_mass) / radius**2
    g_modified = 1 / radius
    rotation_residuals.append(abs(radius * g_newton - radius * g_modified))
    modified_law_residuals.append(abs(g_modified**2 - 1 / radius**2))
    assert halo_mass >= 0
    assert radius * g_newton == radius * g_modified == 1

assert max(rotation_residuals) == max(modified_law_residuals) == 0
assert Fraction(10) in radii
print(f'Exact rotation-curve comparisons: {len(radii)}')
print(f'Maximum squared circular-speed difference: {max(rotation_residuals)}')
print(f'Maximum modified field-law residual: {max(modified_law_residuals)}')
print('At r = 10, enclosed halo masses are 9 and 0 in baryonic mass units.')
