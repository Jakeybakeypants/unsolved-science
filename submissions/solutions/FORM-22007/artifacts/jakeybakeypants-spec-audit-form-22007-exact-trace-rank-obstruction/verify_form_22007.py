from fractions import Fraction
from math import isqrt


def main():
    # The target is an exact projection with trace sqrt(2) - 1.
    # Every projection in M_d has normalized trace r/d for an integer rank r.
    best_residual = None
    for dimension in (10, 100, 1000, 10000, 100000):
        rank = isqrt(2 * dimension * dimension) - dimension
        assert 0 < rank < dimension
        witness = Fraction(rank, dimension)
        residual = 2 * dimension * dimension - (rank + dimension) ** 2
        # Consecutive integer squares certify strict trace error below 1/d.
        assert 0 < residual < 2 * (rank + dimension) + 1
        if best_residual is not None:
            assert Fraction(residual, dimension * dimension) < best_residual
        best_residual = Fraction(residual, dimension * dimension)
        print(f'dimension={dimension}, rank={rank}, exact trace={witness}, integer residual={residual}, 0 < trace error < 1/{dimension}')
    print('Every positive-degree moment equals the trace on both sides by idempotence.')
    print('Exact equality would require (rank + dimension)^2 = 2 * dimension^2.')
    print('The exponent of 2 on the left is even and on the right is odd for every positive dimension, so exact equality is impossible.')


if __name__ == '__main__':
    main()
