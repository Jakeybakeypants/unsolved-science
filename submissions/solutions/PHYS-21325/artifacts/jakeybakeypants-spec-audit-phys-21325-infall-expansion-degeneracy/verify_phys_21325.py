from fractions import Fraction as F

G = F(1)
MASS = F(2, 9)


def shell_state(direction, shell, scale):
    # Parameterization: t = direction * (scale**3 - 1), r = shell * scale**2.
    dt_dscale = direction * 3 * scale**2
    radius = shell * scale**2
    velocity = 2 * shell * scale / dt_dscale
    acceleration = (-direction * 2 * shell / (3 * scale**2)) / dt_dscale
    enclosed_mass = MASS * shell**3
    assert acceleration == -G * enclosed_mass / radius**2
    return radius, velocity


def spectral_bin(direction, chord_half_length, lower_velocity, upper_velocity):
    # At t = 0, the sightline velocity is direction * 2 * z / 3.
    # Return optically thin bin intensity multiplied by pi, with unit emissivity per mass.
    first = lower_velocity / (direction * F(2, 3))
    second = upper_velocity / (direction * F(2, 3))
    left = max(-chord_half_length, min(first, second))
    right = min(chord_half_length, max(first, second))
    pi_times_density = 3 * MASS / 4
    return pi_times_density * max(F(0), right - left)


def main():
    for direction in (-1, 1):
        for shell in (F(1, 4), F(1, 2), F(1)):
            for scale in (F(1, 2), F(1), F(3, 2)):
                shell_state(direction, shell, scale)
    print('Newtonian shell-force residual: exactly zero at all 18 checked states')

    edges = (F(-1), F(-1, 4), F(0), F(1, 8), F(1))
    for impact, half_length in ((F(0), F(1)), (F(3, 5), F(4, 5)), (F(4, 5), F(3, 5))):
        assert impact**2 + half_length**2 == 1
        infall = tuple(spectral_bin(-1, half_length, a, b) for a, b in zip(edges, edges[1:]))
        expansion = tuple(spectral_bin(1, half_length, a, b) for a, b in zip(edges, edges[1:]))
        assert infall == expansion
        assert sum(infall) == 2 * half_length * (3 * MASS / 4)
        bins = ', '.join(str(value) for value in infall)
        print(f'Impact parameter {impact}: identical pi-scaled bins [{bins}], pi-scaled column {sum(infall)}')

    inward_flux = {}
    for direction in (-1, 1):
        radius, velocity = shell_state(direction, F(1, 2), F(1))
        inward_flux[direction] = -4 * radius**2 * (3 * MASS / 4) * velocity
    assert inward_flux[-1] == F(1, 18)
    assert inward_flux[1] == F(-1, 18)
    print(f'Inward mass flux at radius 1/2: collapse {inward_flux[-1]}, expansion {inward_flux[1]}')
    print(f'Absolute flux discrepancy: {abs(inward_flux[-1] - inward_flux[1])}')


if __name__ == '__main__':
    main()
