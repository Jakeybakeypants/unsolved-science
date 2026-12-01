def lamp(door_open, elapsed_seconds, timeout_seconds=None):
    return int(door_open and (timeout_seconds is None or elapsed_seconds < timeout_seconds))


def trace(duration, timeout=None):
    return tuple(lamp(True, t, timeout) for t in range(duration))


def main():
    duration = 600
    cutoff = 30
    continuous = trace(duration)
    timed = trace(duration, cutoff)
    assert all(lamp(False, t) == lamp(False, t, cutoff) == 0 for t in range(duration))
    assert continuous[:cutoff] == timed[:cutoff] == (1,) * cutoff
    first_difference = next(t for t, (a, b) in enumerate(zip(continuous, timed)) if a != b)
    assert first_difference == 30
    seconds_on = (sum(continuous), sum(timed))
    assert seconds_on == (600, 30)
    energy = tuple(5 * seconds for seconds in seconds_on)
    assert energy == (3000, 150)
    print(f'First disagreement: t={first_difference} s, with the door still open')
    print(f'Exact lamp-on durations over 600 s: {seconds_on[0]} s versus {seconds_on[1]} s')
    print(f'Exact energy at an assumed 5 W while lit: {energy[0]} J versus {energy[1]} J')
    for horizon in (1, 30, 600, 3600):
        a = trace(horizon + 1)
        b = trace(horizon + 1, horizon)
        assert a[:horizon] == b[:horizon] and (a[horizon], b[horizon]) == (1, 0)
        print(f'A cutoff at {horizon} s is invisible on [0, {horizon}) but changes the output at t={horizon} s')
    print('Specification counterexample only; no repository verifier was run.')


if __name__ == '__main__':
    main()
