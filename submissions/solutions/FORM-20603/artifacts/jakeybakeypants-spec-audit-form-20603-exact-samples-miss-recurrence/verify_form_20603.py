from fractions import Fraction
from math import factorial, prod


def recurrence_residual(offset, x):
    # For x > 0, the defining integrals for beta(x) and beta(x+1)
    # add to the integral of t**(x-1) from 0 to 1, which is 1/x.
    # The residual for beta plus offset is therefore exactly this sum.
    return offset(x) + offset(x + 1)


def main():
    sample_count = 8
    samples = range(1, sample_count + 1)
    queried_points = range(1, sample_count + 2)
    witness = sample_count + 2
    scale = factorial(sample_count + 1)

    def offset(x):
        return -Fraction(prod(x - point for point in queried_points), scale)

    assert all(offset(point) == 0 for point in queried_points)
    residuals = [recurrence_residual(offset, x) for x in samples]
    assert all(residual == 0 for residual in residuals)
    residual = recurrence_residual(offset, witness)
    assert residual == -11

    # On 0 < t < 1, t**(x-1)/(1+t) lies strictly between 0 and t**(x-1).
    # Hence beta(witness) + offset(witness) is below the exact upper bound.
    upper_bound = Fraction(1, witness) + offset(witness)
    assert upper_bound == Fraction(-9, 10)
    print(f'Exact recurrence checks passed: {len(samples)}/{len(samples)}')
    print(f'Unchanged values at all {len(queried_points)} queried arguments')
    print(f'Exact recurrence residual at x={witness}: {residual}')
    print(f'Perturbed function at x={witness} is strictly below {upper_bound}')


if __name__ == '__main__':
    main()
