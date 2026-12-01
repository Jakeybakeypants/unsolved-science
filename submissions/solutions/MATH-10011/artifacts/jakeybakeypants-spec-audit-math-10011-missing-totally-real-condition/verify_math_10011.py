from fractions import Fraction
from math import gcd


def bernoulli_two(x):
    return x * x - x + Fraction(1, 6)


def quadratic_zeta_minus_one(character):
    conductor = len(character)
    bernoulli = conductor * sum(
        character[a] * bernoulli_two(Fraction(a, conductor))
        for a in range(conductor)
    )
    return bernoulli / 24


def w2(character=None):
    # If roots of order n are fixed under the squared cyclotomic action,
    # the subgroup acting on them has index at most two and exponent at most two.
    # For each odd prime power p^a dividing n, the square image has size
    # phi(p^a)/2, so only 3 and 5 can occur, each to the first power.
    # At 2^a with a >= 3 the square image has size 2^(a-3), so a <= 4.
    # Thus n divides 240. Each character used here has conductor dividing 240.
    order = 240
    for a in range(1, 240):
        if gcd(a, 240) == 1 and (character is None or character[a % len(character)] == 1):
            order = gcd(order, a * a - 1)
    return order


def main():
    real_character = (0, 1, -1, -1, 1)
    imaginary_character = (0, 1, 0, -1)
    cases = (
        ('Q', Fraction(-1, 12), w2(), Fraction(2)),
        ('Q(sqrt(5))', quadratic_zeta_minus_one(real_character), w2(real_character), Fraction(4)),
        ('Q(i)', quadratic_zeta_minus_one(imaginary_character), w2(imaginary_character), Fraction(0)),
    )
    assert tuple(case[1] for case in cases) == (Fraction(-1, 12), Fraction(1, 30), Fraction(0))
    assert tuple(case[2] for case in cases) == (24, 120, 24)
    for field, zeta, weight, expected in cases:
        product = weight * abs(zeta)
        assert product == expected
        print(f'{field}: zeta(-1)={zeta}, w2={weight}, w2*abs(zeta(-1))={product}')
    assert cases[-1][3] < 1
    print('Q(i) is within the catalog wording and gives an exact right-hand side of 0. Every finite group has order at least 1.')


if __name__ == '__main__':
    main()
