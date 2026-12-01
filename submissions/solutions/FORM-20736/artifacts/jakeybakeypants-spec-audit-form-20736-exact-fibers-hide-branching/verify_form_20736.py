from fractions import Fraction
from math import prod


def main():
    sample_points = tuple(range(8))
    witness = Fraction(8)

    def polynomial(z):
        return prod(z - point for point in sample_points)

    normalization = polynomial(witness)

    def radicand(z):
        return 1 - polynomial(z) / normalization

    # The unordered fibers agree exactly whenever the radicand equals 1.
    reference_fiber = frozenset((Fraction(-1), Fraction(1)))
    exact_matches = sum(
        frozenset(w for w in reference_fiber if w * w == radicand(Fraction(point)))
        == reference_fiber
        for point in sample_points
    )
    assert exact_matches == len(sample_points)

    # At the witness the radicand has a simple zero, so it cannot be a holomorphic square.
    witness_value = radicand(witness)
    witness_derivative = -sum(Fraction(1, witness - point) for point in sample_points)
    assert witness_value == 0 and witness_derivative != 0
    print(f'Exact unordered fiber matches: {exact_matches}/{len(sample_points)}')
    print(f'At z={witness}: reference fiber={{-1, 1}}, comparison fiber={{0}}')
    print(f'Comparison radicand at witness: {witness_value}')
    print(f'Comparison radicand derivative at witness: {witness_derivative}')
    print('Reference has entire selections w=1 and w=-1.')
    print('Comparison has no local holomorphic selection at the witness: a holomorphic square has an even zero order.')


if __name__ == '__main__':
    main()
