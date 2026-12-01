from fractions import Fraction as Q


def local_flux(offset):
    return 1 - Q(1, 2) / (1 + (offset / 3) ** 2)


def disk_profile(speed, sin_inclination, points, offsets):
    projected_speed = speed * sin_inclination
    return [
        sum(local_flux(Q(offset) - projected_speed * x) for x, y in points)
        / len(points)
        for offset in offsets
    ]


def main():
    scale = 8
    points = [
        (Q(i, scale), Q(j, scale))
        for i in range(-scale, scale + 1)
        for j in range(-scale, scale + 1)
        if i * i + j * j <= scale * scale
    ]
    offsets = list(range(-24, 25, 6))
    # Edge-on at 20 km/s versus 30 degrees at 40 km/s.
    speed_a, sin_a = Q(20), Q(1)
    speed_b, sin_b = Q(40), Q(1, 2)
    assert speed_a * sin_a == speed_b * sin_b == 20
    # The shift is the same at every projected point. Thus both continuous
    # disk integrals are equal, independently of this sample quadrature.
    a = disk_profile(speed_a, sin_a, points, offsets)
    b = disk_profile(speed_b, sin_b, points, offsets)
    residual = max(abs(u - v) for u, v in zip(a, b))
    control = disk_profile(speed_b, sin_a, points, offsets)
    control_residual = max(abs(u - v) for u, v in zip(a, control))
    assert residual == 0
    assert control_residual > 0
    print(f'Exact profile residual across {len(offsets)} bins: {residual}')
    print(f'Doubling speed at fixed inclination changes flux by up to {float(control_residual):.8f}')
    print(f'Equatorial speeds: {speed_a} and {speed_b} km/s; ratio: {speed_b / speed_a}')
    print(f'If the 20 km/s star is true, the indistinguishable 40 km/s fit errs by {100 * (speed_b - speed_a) / speed_a}%')
    print(f'Any single speed estimate from the common profile has worst-case absolute error at least {(speed_b - speed_a) / 2} km/s')


if __name__ == '__main__':
    main()
