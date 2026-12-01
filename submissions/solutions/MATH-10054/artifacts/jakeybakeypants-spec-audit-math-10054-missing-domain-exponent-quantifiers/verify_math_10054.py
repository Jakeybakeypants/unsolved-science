from fractions import Fraction


def main():
    # The Koebe map k(w) = w/(1-w)^2 maps the disk onto the slit plane.
    # For f = k^{-1}, change of variables gives the integral of |k'|^(2-p)
    # over the disk, where k'(w) = (1+w)/(1-w)^3.
    upper_total = Fraction(0)
    lower_total = Fraction(0)
    previous_scale = None
    for block in range(1, 65):
        scale = Fraction(1, 2 ** (block + 1))
        # At p=4 use w=-1+x+iy. At p=4/3 use w=1-x+iy.
        # In both cases take x in [scale, 2*scale] and y in [0, scale].
        max_near_distance_squared = 5 * scale ** 2
        assert max_near_distance_squared < 2 * scale  # Inside the disk.
        if previous_scale is not None:
            assert 2 * scale == previous_scale  # Disjoint interiors.
        previous_scale = scale
        area = scale ** 2
        assert 2 - 2 * scale >= Fraction(3, 2)
        # At -1 the integrand is |1-w|^6 / |1+w|^2.
        upper_block = area * Fraction(3, 2) ** 6 / max_near_distance_squared
        # At +1 the integrand is |1+w|^(2/3) / |1-w|^2.
        # The numerator is at least 1 throughout the rectangle.
        lower_block = area / max_near_distance_squared
        assert upper_block == Fraction(729, 320)
        assert lower_block == Fraction(1, 5)
        upper_total += upper_block
        lower_total += lower_block
        if block in (1, 8, 64):
            print(f'{block} rectangles: integral >= {upper_total} at p=4 and >= {lower_total} at p=4/3')
    print('For every N, the first N rectangles give lower bounds 729*N/320 and N/5. Both endpoint integrals diverge.')
    print('The disk identity has derivative 1, so its integral is exactly pi for every real exponent.')


if __name__ == '__main__':
    main()
