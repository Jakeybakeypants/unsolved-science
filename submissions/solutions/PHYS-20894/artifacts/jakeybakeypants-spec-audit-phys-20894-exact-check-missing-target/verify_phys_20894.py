from fractions import Fraction


def fundamental_casimir(rank):
    # Sum T_a squared in the fundamental representation of SU(rank).
    # Each off-diagonal generator pair adds 1/2 to its two entries.
    # Diagonal generator k has squared normalization 1/(2*k*(k+1)).
    diagonal = [Fraction(rank - 1, 2) for _ in range(rank)]
    for k in range(1, rank):
        weight = Fraction(1, 2 * k * (k + 1))
        for index in range(k):
            diagonal[index] += weight
        diagonal[k] += k * k * weight
    return diagonal


def constant_spectrum(size):
    return (Fraction(0), Fraction(1))


def closing_spectrum(size, checked_through):
    return (Fraction(0), min(Fraction(1), Fraction(checked_through, size)))


def gap(spectrum):
    return spectrum[1] - spectrum[0]


def main():
    color_factor = fundamental_casimir(3)
    assert color_factor == [Fraction(4, 3)] * 3
    print('Exact SU(3) check: sum of squared fundamental generators = (4/3) I_3')

    checked_through = 64
    for size in range(1, checked_through + 1):
        first = constant_spectrum(size)
        second = closing_spectrum(size, checked_through)
        assert first == second
        assert gap(first) == 1
    print(f'Identical full rational spectra at all {checked_through} checked sizes, with exact gap 1')

    for multiplier in (10, 1000, 1000000):
        size = checked_through * multiplier
        constant_gap = gap(constant_spectrum(size))
        closing_gap = gap(closing_spectrum(size, checked_through))
        assert constant_gap == 1
        assert closing_gap == Fraction(1, multiplier)
        print(f'Size {size}: constant gap {constant_gap}, closing gap {closing_gap}')
    print('Analytic limits: 1 for the constant family, 0 for the 64/size tail')


if __name__ == '__main__':
    main()
