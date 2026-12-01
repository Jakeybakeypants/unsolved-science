from fractions import Fraction
from math import prod


def monic_mahler_measure(roots):
    return prod(max(Fraction(1), abs(root)) for root in roots)


def main():
    print('For each integer n >= 1, x - (1 + 1/n) is monic and irreducible over Q because it is linear.')
    print('Its sole root exceeds 1, so it is not a root of unity. Its Mahler measure is exactly 1 + 1/n.')
    print('For any real delta > 0, choosing an integer n > 1/delta gives 0 < M(f) - 1 < delta.')
    for denominator in (10, 10**6, 10**12, 10**30):
        delta = Fraction(1, denominator)
        n = denominator + 1
        root = Fraction(n + 1, n)
        gap = monic_mahler_measure((root,)) - 1
        assert root > 1 and root.denominator > 1
        assert gap == Fraction(1, n)
        assert 0 < gap < delta
        print(f'n={n}: exact gap {gap} is below {delta}')

    measure = monic_mahler_measure((Fraction(1), Fraction(-1)))
    assert measure == 1
    print(f'x^2 - 1 = (x - 1)(x + 1) is a product of two cyclotomic polynomials and has M = {measure}.')


if __name__ == '__main__':
    main()
