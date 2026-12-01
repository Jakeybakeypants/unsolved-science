from fractions import Fraction as F


def main():
    n = 1000
    q = F(1001, 2000)
    grid = [F(k, n) for k in range(n + 1)]

    for eps in (F(1, 8000000), F(0)):
        # The entire coefficient vector is affine in t, and the cubic is monic.
        def coefficients(t):
            return 1 + t, 1 + t, 1 - q*q + 2*(1 + q)*t + eps

        def determinant(t):
            a, b, c = coefficients(t)
            return a*b - c

        # Positive endpoint coefficients certify positivity throughout the segment.
        assert min(coefficients(F(0)) + coefficients(F(1))) > 0
        grid_min = min(map(determinant, grid))
        witness = determinant(q)
        assert grid_min == F(1, 4000000) - eps > 0
        assert witness == -eps
        print(f'epsilon={eps}: all {len(grid)} exact grid tests pass, including both endpoints')
        print(f'  minimum sampled Hurwitz determinant: {grid_min}')
        print(f'  determinant at unsampled t={q}: {witness}')

        a, b, c = coefficients(q)
        if eps:
            # Routh first column: 1, a, (a*b-c)/a, c.
            column = (F(1), a, witness/a, c)
            changes = sum(x*y < 0 for x, y in zip(column, column[1:]))
            assert changes == 2
            print(f'  exact Routh sign changes: {changes} right-half-plane roots')
        else:
            assert c == a*b and b > 0
            print(f'  exact factorization: (s + {a})(s^2 + {b}); two imaginary-axis roots')


if __name__ == '__main__':
    main()
