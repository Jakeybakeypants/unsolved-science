from fractions import Fraction
from math import prod


def stabilizer_order(signs, point):
    return 1 + int(all(sign * coord == coord for sign, coord in zip(signs, point)))


def density(signs, point):
    return Fraction(1, stabilizer_order(signs, point))


def main():
    # Each sign vector generates an isometric involution of Euclidean four-space.
    # Quotient volume near a point is Euclidean volume divided by its stabilizer order.
    # At the origin this holds for every radius, since the action is linear.
    origin = (0, 0, 0, 0)
    regular = (1, 1, 1, 1)
    witness = (0, 0, 1, 0)
    radii = (Fraction(1, 8), Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(4))
    records = []
    for signs in ((-1, -1, 1, 1), (-1, -1, -1, -1)):
        assert prod(signs) == 1 and all(sign * sign == 1 for sign in signs)
        # Nontrivial stabilizers occur exactly on the fixed subspace.
        # Density 1/2 there rules out a Euclidean tangent; elsewhere the metric is locally flat.
        fixed_dim = sum(sign == 1 for sign in signs)
        codim = 4 - fixed_dim
        apex_density = density(signs, origin)
        volumes = tuple(apex_density * radius ** 4 for radius in radii)
        regular_density = density(signs, regular)
        witness_density = density(signs, witness)
        records.append((apex_density, volumes, regular_density, codim, witness_density))
        print(f'action={signs} fixed dimension={fixed_dim} singular codimension={codim}')
        print(f'  apex density={apex_density}; regular-point density={regular_density}; witness density={witness_density}')
        print(f'  apex ball volumes in Euclidean unit-ball units: {", ".join(map(str, volumes))}')
    a, b = records
    assert a[:3] == b[:3]
    assert a[3:] == (2, Fraction(1, 2)) and b[3:] == (4, Fraction(1))
    print('Exact collision: both regular loci are flat and both apex volume profiles are r^4/2 at every radius in unit-ball units.')
    print('The codimension-at-least-four predicate is false for the first quotient and true for the second.')
    print('These are controls for the missing hypotheses and checks, not counterexamples to the noncollapsed limit theorem.')


if __name__ == '__main__':
    main()
