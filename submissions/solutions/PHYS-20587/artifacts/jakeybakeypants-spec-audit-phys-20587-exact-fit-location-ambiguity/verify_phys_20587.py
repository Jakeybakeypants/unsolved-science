from fractions import Fraction
from math import isqrt


def observations(event, stations):
    x, y, z = event
    return tuple((x - a)**2 + (y - b)**2 + z**2 for a, b in stations)


def exact_locations(stations, data):
    # The first three stations fix x and y squared plus z squared.
    left, center, right, extra = data
    x = Fraction(left - right, 48)
    radius_sq = center - x*x
    a, b = stations[3]
    if b == 0:
        # For this data, the remaining inverse set is a lower semicircle.
        assert x == 0 and radius_sq == 25
        assert left == right == 144 + radius_sq
        assert extra == (x - a)**2 + radius_sq
        return 'continuum', None
    y = (x*x + radius_sq + a*a + b*b - 2*a*x - extra) / (2*b)
    depth_sq = radius_sq - y*y
    assert depth_sq.denominator == 1 and depth_sq > 0
    depth = isqrt(depth_sq.numerator)
    assert depth*depth == depth_sq
    event = (x, y, -depth)
    assert observations(event, stations) == data
    return 'one', event


def main():
    base = ((-12, 0), (0, 0), (12, 0))
    true_event = (0, 3, -4)
    mirror = (0, -3, -4)
    for label, fourth in [('collinear', (5, 0)), ('off-axis', (0, 3))]:
        stations = base + (fourth,)
        data = observations(true_event, stations)
        candidate_data = observations(mirror, stations)
        true_loss = sum((a - b)**2 for a, b in zip(data, observations(true_event, stations)))
        mirror_loss = sum((a - b)**2 for a, b in zip(data, candidate_data))
        count, recovered = exact_locations(stations, data)
        print(f'{label}: stations={len(stations)}, squared arrivals={data}, best exact loss={true_loss}, mirror loss={mirror_loss}, feasible hypocenters={count}')
        if label == 'collinear':
            assert count == 'continuum' and true_loss == mirror_loss == 0
            assert (true_event[1] - mirror[1])**2 == 36
            print('Collinear inverse set: x=0, y^2+z^2=25, z<0. Two exact solutions are 6 km apart.')
        else:
            assert count == 'one' and recovered == true_event
            assert true_loss == 0 and mirror_loss == 1296
            print('The off-axis station resolves the ambiguity without increasing station count.')


if __name__ == '__main__':
    main()
