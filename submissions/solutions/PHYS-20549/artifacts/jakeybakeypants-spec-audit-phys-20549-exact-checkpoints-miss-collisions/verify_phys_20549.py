from fractions import Fraction as Q

TIMES = tuple(range(0, 101, 10))
CENTER = (Q(45), Q(1))
RADIUS_SQ = Q(1, 16)


def state(time, detour):
    time = Q(time)
    if detour and 40 < time < 50:
        u = (time - 40) / 10
        v = u * (1 - u)
        y = 64 * v**3
        vy = Q(192, 10) * v**2 * (1 - 2 * u)
        ay = Q(192, 100) * (2 * v * (1 - 2 * u)**2 - 2 * v**2)
        return time, y, Q(1), vy, Q(0), ay
    return time, Q(0), Q(1), Q(0), Q(0), Q(0)


def separation_sq(row):
    x, y = row[:2]
    return (x - CENTER[0])**2 + (y - CENTER[1])**2


def checkpoint_accepts(trace):
    return len(trace) == len(TIMES) and all(
        row == (Q(t), Q(0), Q(1), Q(0), Q(0), Q(0))
        and separation_sq(row) > RADIUS_SQ
        for t, row in zip(TIMES, trace)
    )


safe = tuple(state(t, False) for t in TIMES)
unsafe = tuple(state(t, True) for t in TIMES)
assert safe == unsafe
assert checkpoint_accepts(safe) and checkpoint_accepts(unsafe)
# On the straight path the squared separation is (t - 45)**2 + 1.
# Its global minimum is attained at t = 45. The detour hits the center there.
safe_min = separation_sq(state(45, False))
unsafe_min = separation_sq(state(45, True))
assert safe_min == 1 and unsafe_min == 0
assert safe_min > RADIUS_SQ > unsafe_min
print(f'Identical exact position, velocity and acceleration at {len(TIMES)} checkpoints')
print(f'Illustrative checkpoint test: straight={checkpoint_accepts(safe)}, detour={checkpoint_accepts(unsafe)}')
print(f'Minimum sampled squared separation for both: {min(map(separation_sq, safe))} m^2')
print(f'Continuous minimum squared separation: straight={safe_min}, detour={unsafe_min} m^2')
print(f'Collision threshold: squared separation <= {RADIUS_SQ} m^2')