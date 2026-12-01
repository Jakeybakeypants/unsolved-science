from fractions import Fraction
from math import prod


def main():
    # At A = -1, diagonal SL2 representations of pi_1(S1 x S2)
    # give skein evaluations. A core circle evaluates to -(z + 1/z).
    # The skein of k parallel core circles therefore evaluates to x**k.
    count = 8
    nodes = [-Fraction(z) - Fraction(1, z) for z in range(2, count + 3)]
    tested, held_out = nodes[:-1], nodes[-1]

    # Vandermonde determinants certify the ranks of the evaluation matrices.
    def determinant(points):
        return prod(right - left for i, left in enumerate(points) for right in points[i + 1:])

    assert determinant(tested) != 0
    assert determinant(nodes) != 0

    # The coefficients represent a linear combination of parallel-core skeins.
    # Multiply by each factor (x - node), storing ascending powers of x.
    coefficients = [Fraction(1)]
    for node in tested:
        expanded = [Fraction(0)] * (len(coefficients) + 1)
        for degree, coefficient in enumerate(coefficients):
            expanded[degree] -= node * coefficient
            expanded[degree + 1] += coefficient
        coefficients = expanded

    def evaluate(point):
        return sum(coefficient * point**degree for degree, coefficient in enumerate(coefficients))

    tested_values = [evaluate(point) for point in tested]
    held_out_value = evaluate(held_out)
    assert all(value == 0 for value in tested_values)
    assert held_out_value != 0
    print(f'Exact rank at {count} trace evaluations: {count}')
    print(f'Certified lower bound on skein dimension after one more evaluation: {count + 1}')
    print(f'Nonzero degree-{count} skein combination on tested evaluations: {[str(value) for value in tested_values]}')
    print(f'Same combination at the additional evaluation: {held_out_value}')
    print('Arbitrarily many distinct rational trace values give arbitrarily large Vandermonde ranks.')


if __name__ == '__main__':
    main()
