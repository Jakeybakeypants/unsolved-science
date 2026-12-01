from fractions import Fraction


def first_repeat(base, value):
    remainder = value
    seen = {remainder: 0}
    digits = []
    while True:
        scaled = base * remainder
        digit = scaled.numerator // scaled.denominator
        remainder = scaled - digit
        digits.append(digit)
        if remainder in seen:
            start = seen[remainder]
            return digits, start, len(digits) - start, remainder
        seen[remainder] = len(digits)


def main():
    base = 2
    width = 64
    finite = Fraction(1, 2)
    infinite = finite + Fraction(1, 3 * base ** width)
    finite_digits, finite_start, finite_period, finite_state = first_repeat(base, finite)
    infinite_digits, infinite_start, infinite_period, infinite_state = first_repeat(base, infinite)
    finite_prefix = (finite_digits + [0] * width)[:width]
    infinite_prefix = infinite_digits[:width]
    assert finite_prefix == infinite_prefix == [1] + [0] * (width - 1)
    assert (finite_start, finite_period, finite_state) == (1, 1, Fraction(0))
    assert (infinite_start, infinite_period, infinite_state) == (width, 2, Fraction(1, 3))
    assert infinite_digits[infinite_start:] == [0, 1]
    print(f'Identical leading binary digits: {width}')
    print(f'Exact input difference: {infinite - finite}')
    print(f'Finite orbit closes at step {len(finite_digits)} with repeated remainder {finite_state} and period {finite_period}.')
    print(f'Infinite orbit closes at step {len(infinite_digits)} with repeated remainder {infinite_state} and period {infinite_period}.')
    print('Both pass exact cycle closure. Only the finite orbit reaches zero.')


if __name__ == '__main__':
    main()
