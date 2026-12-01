from fractions import Fraction
from itertools import combinations


def prefix(n, closed, include_endpoints=False):
    start = 0 if closed and include_endpoints else 1
    stop = n + 1 if closed and include_endpoints else n
    return tuple(range(start, stop))


def exact_distances(points):
    return tuple(b - a for a, b in combinations(points, 2))


def covering_radius(points, n):
    interior = max(Fraction(b - a, 2 * n) for a, b in zip(points, points[1:]))
    return max(Fraction(points[0], n), Fraction(n - points[-1], n), interior)


def one_component_deletions(points, n):
    # Each numerator represents x = k/n. Deleting x leaves one component
    # per nonempty side, because each side is an interval. At an interior
    # point, the midpoints with 0 and 1 witness both nonempty sides.
    return sum((k > 0) + (k < n) == 1 for k in points)


def main():
    print('Open interval versus closed interval: exact dense-sample collision')
    for level in (3, 5, 8):
        n = 2 ** level
        open_d = prefix(n, closed=False)
        closed_d = prefix(n, closed=True)
        closed_e = prefix(n, closed=True, include_endpoints=True)
        assert open_d == closed_d
        left = exact_distances(open_d)
        right = exact_distances(closed_d)
        delta = Fraction(max(abs(a - b) for a, b in zip(left, right)), n)
        radius = covering_radius(open_d, n)
        # Boundary gaps contribute their supremum in either ambient interval.
        assert radius == covering_radius(closed_d, n) == Fraction(1, n)
        d_count = one_component_deletions(closed_d, n)
        e_count = one_component_deletions(closed_e, n)
        assert delta == 0 and (d_count, e_count) == (0, 2)
        print(f'level={level}: points={len(open_d)}, exact pairs={len(left)}, max distance error={delta}, shared covering radius={radius}')
        print(f'  Closed interval: deletion leaves one component at {d_count} D points versus {e_count} E points')
    print('At every level the shared prefix is precisely the interior dyadic grid.')
    print('Its nested union D is dense in both spaces; E adds both endpoints to D.')
    print('The closed interval cannot map D onto E by a homeomorphism.')
    print('The open interval is countable dense homogeneous by order back-and-forth.')


if __name__ == '__main__':
    main()
