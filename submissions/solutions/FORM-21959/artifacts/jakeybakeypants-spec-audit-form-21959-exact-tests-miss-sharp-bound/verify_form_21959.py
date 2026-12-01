from fractions import Fraction


def main():
    # Normalize the order-one-half Riemann-Liouville integral at x=1.
    # The resulting functional is J(f) = integral_0^1 f(t)/(2*sqrt(1-t)) dt.
    # Integration by parts gives J(t**n) = (2*n)/(2*n+1) * J(t**(n-1)).
    # Every monomial in this example has supremum norm one on [0, 1].
    threshold = Fraction(3, 4)
    constant_value = Fraction(1)
    value = constant_value
    scores = []
    for degree in range(1, 101):
        value *= Fraction(2 * degree, 2 * degree + 1)
        scores.append(value)

    assert max(scores) == Fraction(2, 3)
    assert all(score <= threshold for score in scores)
    assert constant_value > threshold
    print(f'Exact checks passed: {len(scores)}/{len(scores)}')
    print(f'Largest tested ratio: {max(scores)}; asserted bound: {threshold}')
    print(f'Admissible constant f(t)=1 gives ratio {constant_value}, exceeding the bound by {constant_value - threshold}')
    print('The kernel is nonnegative and has unit mass, so the sharp bound is exactly 1.')


if __name__ == '__main__':
    main()
