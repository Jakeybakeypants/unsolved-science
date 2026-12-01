from fractions import Fraction as F


def state(t, detour):
    t = F(t)
    s = t - 6
    if detour and abs(s) <= 2:
        q = 1 - s * s / 4
        return t, q * q, F(1), -s * q
    return t, F(0), F(1), F(0)


def main():
    # Synthetic route: the closed obstacle is [23/4, 25/4] x [-1/4, 1/4].
    ticks = (0, 4, 8, 12)
    straight = tuple(state(t, False) for t in ticks)
    detour = tuple(state(t, True) for t in ticks)
    assert straight == detour
    assert straight[0] == (0, 0, 1, 0)
    assert straight[-1] == (12, 0, 1, 0)
    assert state(6, False)[:2] == (6, 0)
    assert state(6, True)[:2] == (6, 1)

    # On the straight path x=t and y=0, so collision is exactly this interval.
    half_width = F(1, 4)
    enter, leave = 6 - half_width, 6 + half_width
    assert 4 < enter < leave < 8
    collision_duration = leave - enter

    # Continuous detour certificate, not a finer sampling check:
    # |s| >= r gives horizontal clearance >= r - half_width.
    # |s| <= r gives y >= (1 - r*r/4)^2 and hence vertical clearance.
    r = F(1, 2)
    assert half_width < r < 2
    min_y_inside = (1 - r * r / 4) ** 2
    clearance = min(r - half_width, min_y_inside - half_width)
    assert collision_duration == F(1, 2)
    assert clearance == F(1, 4)

    print(f'Identical exact position and velocity at all {len(ticks)} samples: {straight == detour}')
    print('Both reach (12, 0) at t=12.')
    print(f'Straight path: collision on [{enter}, {leave}], duration={collision_duration}.')
    print(f'Detour: no collision; certified continuous L-infinity clearance >= {clearance}.')
    print('Thus a verifier using only those exact observations cannot distinguish the safety outcomes.')


if __name__ == '__main__':
    main()
