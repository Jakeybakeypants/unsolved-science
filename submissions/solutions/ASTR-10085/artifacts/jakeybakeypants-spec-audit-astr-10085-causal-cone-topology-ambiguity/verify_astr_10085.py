from fractions import Fraction
from itertools import product


def distance_squared(point, period=None):
    if period is None:
        return sum(x * x for x in point)
    residues = [x % period for x in point]
    return sum(min(r, period - r) ** 2 for r in residues)


def count(points, radius, period=None):
    visible = sum(distance_squared(p, period) <= radius ** 2 for p in points)
    return visible, len(points) - visible


def main():
    # Flat dust FLRW with conformal scale factor a(eta) = eta squared.
    # Compare its spatial cover with the cubic torus quotient of period 4.
    # Integer comoving sites are passive dust markers, not extra mass.
    period = 4
    observer_eta = Fraction(1)
    slice_eta = Fraction(1, 2)
    radius = observer_eta - slice_eta

    # All past-cone slices have diameter at most 2. Distinct lifts of
    # a quotient point are separated by at least 4, so no slice wraps
    # onto itself. The quotient preserves the metric and marker labels.
    max_diameter = 2 * observer_eta
    assert max_diameter < period
    print(f'Past-cone diameter bound: {max_diameter}; shortest nonzero quotient translation: {period}')

    torus = tuple(product(range(period), repeat=3))
    torus_counts = count(torus, radius, period)
    assert torus_counts == (1, 63)
    print(f'Torus: {torus_counts[0]} observable marker, {torus_counts[1]} outside the causal past')

    for n in (1, 5, 10):
        cover_box = tuple(product(range(-n, n + 1), repeat=3))
        box_counts = count(cover_box, radius)
        assert box_counts == (1, (2 * n + 1) ** 3 - 1)
        print(f'Cover box of half-width {n}: {box_counts[0]} observable marker, {box_counts[1]} outside the causal past')

    # For every positive integer k, (k, 0, 0) is a different marker
    # and has squared distance k squared, bounded below by 1.
    assert 0 < radius ** 2 < 1
    print(f'Infinite cover certificate: k -> (k, 0, 0), k >= 1; squared distance >= 1 > {radius ** 2}')


if __name__ == '__main__':
    main()
