from fractions import Fraction as F

V0 = F(10)  # V
E0 = F(10)  # V/m
H = F(1)  # m
mg_over_q = F(115, 16)  # N/C, for a positively charged grain


def sheath(n, z):
    L = n * V0 / E0
    u = max(F(0), 1 - z / L)
    return V0 * u ** n, E0 * u ** (n - 1)


margins = []
for n in (2, 4):
    L = n * V0 / E0
    surface_v, surface_e = sheath(n, F(0))
    target_v, _ = sheath(n, H)
    far_v, far_e = sheath(n, L)
    assert (surface_v, surface_e, far_v, far_e) == (V0, E0, 0, 0)
    # Planar Poisson: rho / epsilon_0 = dE/dz. Its integral is
    # the field difference, so both sheaths have the same column charge.
    column_over_epsilon = far_e - surface_e
    launch_force_over_q = surface_e - mg_over_q
    # In the sheath dE/dz = -(n-1)*E0/L times a nonnegative power.
    # Thus K(z)/q is concave, with K(0)=0. A positive value at H
    # guarantees positive kinetic energy at every intermediate height.
    margin = surface_v - target_v - mg_over_q * H
    assert launch_force_over_q == F(45, 16) > 0
    margins.append(margin)
    print(f'n={n}: V(0)={surface_v} V, E(0)={surface_e} V/m, column charge / epsilon_0={column_over_epsilon} V/m')
    print(f'  launch force / q={launch_force_over_q} N/C, energy margin / q at {H} m={margin} V, reaches target={margin > 0}')

assert margins == [F(5, 16), -F(45, 128)]
print('Exact counterexample: identical surface lift and column charge, opposite lofting outcomes.')