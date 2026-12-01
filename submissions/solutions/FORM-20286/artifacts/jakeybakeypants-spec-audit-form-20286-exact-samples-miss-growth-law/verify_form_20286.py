from fractions import Fraction
from math import factorial, prod


def reference(x):
    return 2 ** x


def candidate(x, sample_count):
    vanishing_factor = prod(x - k for k in range(sample_count))
    normalized_factor = Fraction(vanishing_factor, factorial(sample_count))
    return reference(x) * (1 + normalized_factor ** 2)


def main():
    for sample_count in (8, 32, 128):
        residuals = [abs(candidate(x, sample_count) - reference(x))
                     for x in range(sample_count)]
        held_out = candidate(sample_count, sample_count)
        expected = reference(sample_count)
        law_residual = abs(held_out - candidate(sample_count - 1, sample_count)
                           * candidate(1, sample_count))
        assert max(residuals) == 0
        assert held_out == 2 * expected
        assert law_residual == expected
        print(f'{sample_count} exact checks, max residual {max(residuals)}')
        print(f'Held-out x={sample_count}, expected {expected}, candidate {held_out}')
        print(f'Multiplicative-law residual at ({sample_count - 1}, 1): {law_residual}')


if __name__ == '__main__':
    main()
