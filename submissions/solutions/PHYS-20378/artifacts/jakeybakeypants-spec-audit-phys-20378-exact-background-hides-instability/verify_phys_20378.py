from math import isqrt


def derivative(poly, axis):
    result = {}
    for powers, coefficient in poly.items():
        degree = powers[axis]
        if degree:
            reduced = list(powers)
            reduced[axis] -= 1
            result[tuple(reduced)] = coefficient * degree
    return result


def restrict_y_zero(poly):
    return {i: c for (i, j), c in poly.items() if j == 0}


def mode_exponents(h, mass_squared):
    # Homogeneous canonical scalar perturbation: r^2 + 3 H r + m^2 = 0.
    discriminant = (3 * h) ** 2 - 4 * mass_squared
    root = isqrt(discriminant)
    assert root * root == discriminant
    numerators = (-3 * h - root, -3 * h + root)
    assert all(n % 2 == 0 for n in numerators)
    roots = tuple(n // 2 for n in numerators)
    assert all(r * r + 3 * h * r + mass_squared == 0 for r in roots)
    return roots


def main():
    # Canonical two-scalar EFTs in reduced Planck units, not string embeddings.
    common = {(0, 0): 3, (2, 0): 1, (0, 4): 1}
    potentials = {'decaying': common | {(0, 2): 1},
                  'growing': common | {(0, 2): -2}}
    h = 1
    results = {}
    for label, potential in potentials.items():
        gradient = [derivative(potential, axis) for axis in range(2)]
        assert restrict_y_zero(potential) == {0: 3, 2: 1}
        assert [restrict_y_zero(g) for g in gradient] == [{1: 2}, {}]
        energy = potential[(0, 0)]
        # At rest at the origin: Friedmann, Raychaudhuri, scalar equations.
        h_dot = 0
        residuals = (3 * h * h - energy, h_dot,
                     *(g.get((0, 0), 0) for g in gradient))
        assert residuals == (0, 0, 0, 0)
        hessian = tuple(tuple(derivative(g, axis).get((0, 0), 0)
                              for axis in range(2)) for g in gradient)
        assert hessian[0][1] == hessian[1][0] == 0
        masses = (hessian[0][0], hessian[1][1])
        exponents = tuple(mode_exponents(h, m) for m in masses)
        results[label] = (masses, exponents)
        print(f'{label}: H={h}, V={energy}, residuals={residuals}, m^2={masses}, mode exponents={exponents}')
    assert results == {'decaying': ((2, 2), ((-2, -1), (-2, -1))),
                       'growing': ((2, -4), ((-2, -1), (-4, 1)))}
    print('Exact collision: identical restricted potential, gradient, and de Sitter background; opposite transverse stability.')


if __name__ == '__main__':
    main()
