from fractions import Fraction


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def certify_mode(k, v, rate):
    # u = v cos(k dot x) exp(-rate t) on the 2pi-periodic torus.
    # Temperature and pressure vanish. Horizontal viscosity is one.
    assert k != (0, 0)
    # k dot v is the divergence coefficient and the factor in advection.
    assert dot(k, v) == 0
    # Coefficients of the common cosine in u_t - partial_xx u.
    assert tuple((k[0] ** 2 - rate) * a for a in v) == (0, 0)
    # For E = mean(|u|^2)/2, a nonzero cosine has mean square 1/2.
    energy = Fraction(dot(v, v), 4)
    dissipation = k[0] ** 2 * 2 * energy
    return energy, dissipation


def main():
    # Orthogonal modes: the smallest k_x squared gives the sharp
    # dissipation-to-squared-norm ratio on this entire finite subspace.
    tested = [(kx, ky) for kx in range(1, 5) for ky in range(-4, 5)]
    ratios = []
    for kx, ky in tested:
        energy, dissipation = certify_mode((kx, ky), (-ky, kx), kx ** 2)
        ratios.append(dissipation / (2 * energy))
    assert min(ratios) == 1
    print(f'Exact minimum D/(2E) on the {len(tested)} tested modes: {min(ratios)}')

    damped = certify_mode((1, 0), (0, 1), 1)
    undamped = certify_mode((0, 1), (1, 0), 0)
    assert damped == (Fraction(1, 4), Fraction(1, 2))
    assert undamped == (Fraction(1, 4), Fraction(0))
    print(f'Damped shear: E(0)={damped[0]}, D(0)={damped[1]}')
    print(f'Undamped shear: E(0)={undamped[0]}, D(0)={undamped[1]}')

    # At t = log(2), exp(-rate t) = 2**(-rate) exactly.
    damped_final = damped[0] * Fraction(1, 2) ** 2
    undamped_final = undamped[0]
    asserted_bound = undamped[0] * Fraction(1, 4)
    assert damped_final == asserted_bound
    assert undamped_final == 4 * asserted_bound
    print(f'At t=log(2): damped E={damped_final}, undamped E={undamped_final}')
    print(f'The undamped shear exceeds the restricted decay bound by {undamped_final / asserted_bound}x')


if __name__ == '__main__':
    main()
