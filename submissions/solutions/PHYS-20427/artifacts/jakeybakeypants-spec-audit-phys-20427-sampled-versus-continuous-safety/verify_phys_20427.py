from fractions import Fraction as Q


def state(t, detour):
    # Position and velocity of a point vehicle on the unit time interval.
    x = 2 * t - 1
    y = detour * 16 * (t * (1 - t)) ** 2
    vy = detour * 32 * t * (1 - t) * (1 - 2 * t)
    return x, y, Q(2), vy


def distance_squared(s):
    return s[0] ** 2 + s[1] ** 2


def main():
    radius = Q(1, 4)
    ticks = (Q(0), Q(1))
    straight = tuple(state(t, 0) for t in ticks)
    detour = tuple(state(t, 1) for t in ticks)
    assert straight == detour
    sampled_min = min(map(distance_squared, straight))
    assert sampled_min == 1 and sampled_min > radius ** 2

    # The straight path touches the disk at these times and is inside between them.
    entry = (1 - radius) / 2
    exit_time = (1 + radius) / 2
    assert distance_squared(state(entry, 0)) == radius ** 2
    assert distance_squared(state(exit_time, 0)) == radius ** 2
    assert distance_squared(state(Q(1, 2), 0)) == 0
    assert exit_time - entry == Q(1, 4)

    # Outside [1/4, 3/4], abs(x) >= 1/2. Inside it,
    # t*(1-t) = 1/4 - (t-1/2)^2 >= 3/16, so y >= 9/16.
    left = Q(1, 4)
    right = Q(3, 4)
    outside_bound = min(abs(state(left, 1)[0]), abs(state(right, 1)[0]))
    inside_bound = 16 * (Q(1, 4) - (Q(1, 2) - left) ** 2) ** 2
    clearance_bound = min(outside_bound, inside_bound) - radius
    assert clearance_bound == Q(1, 4)

    print('Identical sampled position and velocity at t = 0 and 1:', straight)
    print('Both pass the exact sampled check: minimum squared distance', sampled_min, '>', radius ** 2)
    print('Straight path intersects the closed obstacle for t in', (str(entry), str(exit_time)))
    print('Intersection duration:', exit_time - entry, '; minimum signed clearance:', -radius)
    print('Detour certified continuous clearance lower bound:', clearance_bound)
    print('Exact endpoint safety does not imply continuous collision exclusion.')


if __name__ == '__main__':
    main()
