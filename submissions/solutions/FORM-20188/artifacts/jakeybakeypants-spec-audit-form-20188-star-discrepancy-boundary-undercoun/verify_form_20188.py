from itertools import product

SCALE = 10


def discrepancy_numerators(point):
    grid = ((0, point[0], SCALE), (0, point[1], SCALE))
    denominator = SCALE ** 2
    closed_only = 0
    exact = 0
    for x, y in product(*grid):
        volume = x * y
        strict_count = int(point[0] < x and point[1] < y)
        closed_count = int(point[0] <= x and point[1] <= y)
        closed_only = max(closed_only, abs(denominator * closed_count - volume))
        exact = max(exact, volume - denominator * strict_count,
                    denominator * closed_count - volume)
    return closed_only, exact


def main():
    denominator = SCALE ** 2
    threshold = 20
    for point, expected in (((9, 9), (19, 90)), ((5, 5), (75, 75))):
        closed_only, exact = discrepancy_numerators(point)
        assert (closed_only, exact) == expected
        print(f'Point {point} in tenths: closed-grid score {closed_only}/{denominator}, star discrepancy {exact}/{denominator}')
    corner_closed, corner_exact = discrepancy_numerators((9, 9))
    center_closed, center_exact = discrepancy_numerators((5, 5))
    assert corner_closed <= threshold < corner_exact
    assert corner_closed < center_closed and corner_exact > center_exact
    assert 9 * SCALE == corner_exact
    print(f'Threshold {threshold}/{denominator}: closed-grid score passes and true star discrepancy fails')
    print('Witness: the half-open box [0,9/10) x [0,1) has count 0 and volume 90/100')
    print('The two exact-integer scores reverse the ranking of the point sets')


if __name__ == '__main__':
    main()
