from fractions import Fraction as F


HIGGS_COEFFS = (F(1), F(0), F(-2), F(0), F(1))


def slice_coeffs(k):
    return tuple(a * (1 + k * F(0)) for a in HIGGS_COEFFS)


def potential_and_gradient(h, q, k):
    u = sum(a * h**i for i, a in enumerate(HIGGS_COEFFS))
    du = sum(i * a * h**(i - 1) for i, a in enumerate(HIGGS_COEFFS) if i)
    factor = 1 + k * q
    return u * factor, du * factor, k * u


def ratio_sq(h, q, k):
    v, dh, dq = potential_and_gradient(h, q, k)
    assert v > 0
    return (dh**2 + dq**2) / v**2


def main():
    a, b = F(0), F(2)
    c_sq = F(1)
    assert slice_coeffs(a) == slice_coeffs(b) == HIGGS_COEFFS
    print('Identical exact q=0 Higgs polynomials:', HIGGS_COEFFS)

    origin_a = ratio_sq(F(0), F(0), a)
    origin_b = ratio_sq(F(0), F(0), b)
    assert origin_a == 0 < c_sq < origin_b == 4
    print('At h=q=0, squared full-gradient ratio: A =', origin_a, 'B =', origin_b, 'threshold =', c_sq)

    lo, hi = -F(1, 4), F(1, 4)
    factor_min, factor_max = sorted((1 + b * lo, 1 + b * hi))
    assert 0 < factor_min <= factor_max
    # The affine factor stays between its endpoint values on the entire interval.
    # At V > 0, the q term of the squared ratio is k^2 / factor^2.
    # The h term is nonnegative, so the q term certifies the full bound.
    lower_bound_sq = (b / factor_max)**2
    assert lower_bound_sq == F(16, 9) > c_sq
    print('Exact lower bound for B over all points with V > 0 and |q| < 1/4:', lower_bound_sq)
    print('A fails at the origin; B passes throughout the patch. No Higgs-slice derivative distinguishes them.')


if __name__ == '__main__':
    main()
