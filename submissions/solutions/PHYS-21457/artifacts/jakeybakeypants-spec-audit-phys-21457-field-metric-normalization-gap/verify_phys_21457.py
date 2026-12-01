from fractions import Fraction


def main():
    cutoff = Fraction(1)
    coordinate_interval = Fraction(8)
    # In Planck units take V(x) = exp(-2*x) and m_n(x) = n*exp(-2*x).
    # Their negative logarithmic derivatives with respect to x are exactly 2.
    coordinate_slope = Fraction(2)
    canonical_slopes = []
    for metric_root in (Fraction(1), Fraction(4)):
        # The kinetic metric is G_xx = metric_root**2.
        # Canonical distance from x = 0 to x = 8 is metric_root*8.
        distance = metric_root * coordinate_interval
        gradient_ratio = coordinate_slope / metric_root
        tower_rate = coordinate_slope * coordinate_interval / distance
        assert gradient_ratio == tower_rate
        canonical_slopes.append((gradient_ratio, tower_rate))
        print(f'G_xx={metric_root**2}, distance={distance}, coordinate slopes={coordinate_slope}, canonical gradient ratio={gradient_ratio}, canonical tower rate={tower_rate}')
        print(f'At illustrative cutoff {cutoff}: coordinate pass={coordinate_slope >= cutoff}, invariant pass={min(gradient_ratio, tower_rate) >= cutoff}')
    assert canonical_slopes == [(Fraction(2), Fraction(2)), (Fraction(1, 2), Fraction(1, 2))]
    assert all(value >= cutoff for value in canonical_slopes[0])
    assert all(value < cutoff for value in canonical_slopes[1])
    print('Identical exact coordinate data give opposite outcomes for both invariant inequalities.')


if __name__ == '__main__':
    main()
