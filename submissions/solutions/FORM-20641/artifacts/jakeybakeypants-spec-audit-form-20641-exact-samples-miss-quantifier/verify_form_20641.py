from fractions import Fraction
from math import prod


def main():
    points = tuple(Fraction(k, 32) for k in range(32))
    witness = Fraction(1)
    normalization = prod((witness - point) ** 2 for point in points)

    def candidate(x):
        return prod((x - point) ** 2 for point in points) / normalization

    residuals = tuple(abs(candidate(point)) for point in points)
    exact_sample_check = all(residual == 0 for residual in residuals)
    witness_residual = abs(candidate(witness))
    assert exact_sample_check
    assert witness_residual == 1
    print(f'Exact rational sample check passed: {exact_sample_check}')
    print(f'Checked points: {len(points)}, maximum exact residual: {max(residuals)}')
    print(f'Candidate polynomial degree: {2 * len(points)}')
    print(f'Universal identity on [0, 1] fails at x={witness}, exact residual: {witness_residual}')


if __name__ == '__main__':
    main()
