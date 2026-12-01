from fractions import Fraction as Q


def audit(checked_probabilities):
    lo, hi = Q(1, 4), Q(3, 4)
    knots = sorted({lo, hi} | {p for p in checked_probabilities if lo < p < hi})
    a, b = max(zip(knots, knots[1:]), key=lambda pair: pair[1] - pair[0])
    d = b - a

    def transport(p):
        if not a < p < b:
            return p
        t = (p - a) / d
        return p + d * (t * (1 - t)) ** 2

    # Inside the gap, T prime is 1 + 2*t*(1-t)*(1-2*t).
    # Since t*(1-t) is at most 1/4, T prime is at least 1/2.
    derivative_lower_bound = 1 - 2 * Q(1, 4)
    assert derivative_lower_bound == Q(1, 2)
    assert transport(Q(0)) == 0 and transport(Q(1)) == 1
    assert all(transport(p) == p for p in checked_probabilities)
    midpoint = (a + b) / 2
    exact_error = transport(midpoint) - midpoint
    assert exact_error == d / 16
    assert exact_error >= Q(1, 32 * (len(checked_probabilities) + 1))
    return midpoint, exact_error


def main():
    # Use exact probability levels of F6 quantiles, not a surrogate CDF.
    # For any continuous CDF F6, G(x) = T(F6(x)) is also a CDF.
    # The checked x values are F6 quantiles at these exact levels.
    checked = [Q(k, 16) for k in range(1, 16)]
    midpoint, error = audit(checked)
    assert error == Q(1, 256)
    print(f'Exact matches for G and F6: {len(checked)}/{len(checked)} checked quantiles')
    print('Both tails are unchanged: T is the identity outside the central probability gap')
    print(f'At the F6 quantile of level {midpoint}, G minus F6 = {error}')
    print(f'Exact Kolmogorov distance: {error}, since t*(1-t) peaks at 1/4')
    print('This demonstrates a finite-check specification gap, not a live adapter bypass.')


if __name__ == '__main__':
    main()
