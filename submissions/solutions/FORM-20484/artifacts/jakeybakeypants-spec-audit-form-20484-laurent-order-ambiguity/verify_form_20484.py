from fractions import Fraction


def laurent_through_constant(num, den):
    """Return exact Laurent coefficients from the leading power through zero."""
    n = next(i for i, a in enumerate(num) if a)
    d = next(i for i, a in enumerate(den) if a)
    first = n - d
    coeffs = []
    for j in range(1 - first):
        target = Fraction(num[n + j] if n + j < len(num) else 0)
        known = sum(den[d + i] * coeffs[j - i]
                    for i in range(1, min(j + 1, len(den) - d)))
        coeffs.append((target - known) / den[d])
    return dict(zip(range(first, 1), coeffs))


def main():
    for k in (1, 1_000_000):
        # F = x/y + y/x + k*x/(x+y). In t = x/y its denominator
        # is t*(1+t). Both lists are padded to the common degree 3.
        num = [1, 1, 1 + k, 1]
        den = [0, 1, 1, 0]
        # Reversing both lists expresses the same function in u = 1/t.
        x_first = laurent_through_constant(num, den)
        y_first = laurent_through_constant(num[::-1], den[::-1])
        # Each inner constant is independent of the outer variable,
        # so extracting the outer constant does not change it.
        assert x_first == {-1: Fraction(1), 0: Fraction(0)}
        assert y_first == {-1: Fraction(1), 0: Fraction(k)}
        print(f'k={k}: x-first finite part={x_first[0]}, '
              f'y-first finite part={y_first[0]}, '
              f'exact gap={y_first[0] - x_first[0]}, '
              f'leading coefficients in x/y and y/x={x_first[-1]},{y_first[-1]}')


if __name__ == '__main__':
    main()
