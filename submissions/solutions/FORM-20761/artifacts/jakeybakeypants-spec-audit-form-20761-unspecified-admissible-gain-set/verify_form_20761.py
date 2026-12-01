from fractions import Fraction


def cost(k):
    return 3 * k**4 - k**3 - 6 * k**2 + 3 * k + 5


def main():
    restricted = (Fraction(1, 2), Fraction(3, 2))
    full = (Fraction(-3, 2), Fraction(3, 2))
    candidate = Fraction(1)
    challenger = Fraction(-1)

    # Both gain sets give stable closed loops with pole k / 2
    for lower, upper in (restricted, full):
        assert max(abs(lower / 2), abs(upper / 2)) == Fraction(3, 4)

    # Each identity compares polynomials of degree at most four
    # Agreement at five distinct arguments proves the identity
    for k in map(Fraction, range(-2, 3)):
        assert cost(k) - 4 == (k - 1)**2 * (3 * k**2 + 5 * k + 1)
        assert 12 * cost(k) == (k + 1)**2 * ((6 * k - 7)**2 + 11)

    # The restricted quadratic is increasing for positive k
    lower, upper = restricted
    assert lower > 0 and lower < candidate < upper
    factor_lower_bound = 3 * lower**2 + 5 * lower + 1
    assert factor_lower_bound == Fraction(17, 4)
    assert cost(candidate) == 4

    # The full-set identity is nonnegative everywhere and vanishes at -1
    lower, upper = full
    assert lower < challenger < candidate < upper
    assert cost(challenger) == 0
    gap = cost(candidate) - cost(challenger)
    assert gap == 4

    print('Maximum absolute closed-loop pole on either gain set = 3/4')
    print('Restricted gain set [1/2, 3/2] has exact minimum 4 at k = 1')
    print('Full gain set [-3/2, 3/2] has exact minimum 0 at k = -1')
    print(f'The same feasible submission k = 1 has full-set optimality gap {gap}')


if __name__ == '__main__':
    main()
