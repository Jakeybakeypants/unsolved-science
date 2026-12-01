from fractions import Fraction


def main():
    # E consists of all base-6 expansions with digits 0, 1, 2.
    # A level-n cylinder lies in [p/6**n, (p+2/5)/6**n]
    # for an integer prefix p and has uniform Bernoulli mass 3**(-n).
    # If 6**(-n-1) < r <= 6**(-n), an interval of length r meets
    # at most two cylinders: the eligible grid starts span at most
    # (1+2/5)/6**n, less than two grid spacings.
    # Since 3**5 > 6**3, its mass is at most
    # 2*3**(-n) <= 2*6**(-3*n/5) < 12*r**(3/5).
    # The mass distribution principle gives dim_H(E) >= 3/5.
    base = 6
    digits = (0, 1, 2)
    size = len(digits)
    tail = Fraction(max(digits), base - 1)
    assert 1 + tail < 2
    assert size**5 > base**3
    assert Fraction(3, 5) > Fraction(1, 2)
    print(f'd=1: dim_H(E) >= 3/5 > 1/2; exact comparison: {size**5} > {base**3}')

    # At every level n, the difference prefixes have at most 5**n
    # possibilities. The remaining tail lies in [-tail, tail]/6**n.
    # Taking absolute values cannot increase the interval lengths.
    difference_digits = {a - b for a in digits for b in digits}
    ratio = Fraction(len(difference_digits), base)
    assert 0 < ratio < 1
    print(f'All levels n: distance-set cover length <= {2 * tail} * ({ratio})**n -> 0')
    for n in (1, 10, 50, 100):
        bound = 2 * tail * ratio**n
        print(f'n={n:3d}: cover length <= {float(bound):.6e} (decimal display of exact rational bound)')
    assert 2 * tail * ratio**100 < Fraction(1, 10**8)
    print('Conclusion: compact E passes the dimension threshold, but its distance set has Lebesgue measure zero.')


if __name__ == '__main__':
    main()
