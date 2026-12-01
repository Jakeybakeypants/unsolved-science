from fractions import Fraction as F
from itertools import product


def amplitude(t):
    b = t * (t - F(1, 2)) * (t - 1)
    db = 3 * t * t - 3 * t + F(1, 2)
    return b * b, 2 * b * db


def velocity(t, xyz):
    x, y, z = xyz
    q = x*x + y*y + z*z
    a, _ = amplitude(t)
    return tuple(a * (1 - q) * v for v in (-y, x, 0))


def residual(t, xyz):
    # Unit viscosity, zero forcing and zero pressure on the unit ball.
    x, y, z = xyz
    q = x*x + y*y + z*z
    a, da = amplitude(t)
    w = (-y, x, 0)
    # The Laplacian of (1 - q) * w is -10 * w in three dimensions.
    # The convective term is -a*a * (1 - q)**2 * (x, y, 0).
    linear = da * (1 - q) + 10 * a
    radial = -a*a * (1 - q)**2
    return tuple(linear * v + radial * r for v, r in zip(w, (x, y, 0)))


def residual_curl_z(t, xyz):
    x, y, z = xyz
    q = x*x + y*y + z*z
    a, da = amplitude(t)
    # The radial convective term has zero z-component of curl.
    return 2 * (da * (1 - q - x*x - y*y) + 10 * a)


def main():
    times = (F(0), F(1, 2), F(1))
    grid = tuple(F(i, 4) for i in range(-4, 5))
    points = [p for p in product(grid, repeat=3) if sum(v*v for v in p) <= 1]
    zero = (F(0), F(0), F(0))
    assert all(amplitude(t) == (0, 0) for t in times)
    assert all(velocity(times[0], p) == zero for p in points)
    assert all(residual(t, p) == zero for t, p in product(times, points))
    t = F(1, 4)
    p = (F(1, 2), F(0), F(0))
    boundary = (F(3, 5), F(4, 5), F(0))
    assert velocity(t, boundary) == zero
    r = residual(t, p)
    curl_z = residual_curl_z(t, p)
    assert r == (F(-729, 536870912), F(9, 1024), F(0))
    assert curl_z == F(39, 1024)
    print(f'{len(times) * len(points)} exact momentum checks: all zero')
    print('At t=1/4, (x,y,z)=(1/2,0,0), residual:', ', '.join(map(str, r)))
    print(f'Exact z-curl of held-out residual: {curl_z}; no pressure can cancel it')


if __name__ == '__main__':
    main()
