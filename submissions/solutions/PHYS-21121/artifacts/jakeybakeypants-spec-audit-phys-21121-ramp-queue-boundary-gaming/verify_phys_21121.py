from collections import deque
from fractions import Fraction


def measure(period, horizon):
    outside = deque(i % 2 for i in range(8))
    inside = deque()
    completed = [0, 0]
    arrived = 8
    network_time = ramp_wait = last_exit = 0
    for t in range(horizon):
        mainline = (0, 1) if t < 4 else ()
        arrived += len(mainline)
        quota = 8 if period is None else int(t % period == 0)
        for _ in range(min(quota, len(outside))):
            inside.append(outside.popleft())

        # Count occupancy during the slot; departures occur at its end.
        network_time += len(mainline) + len(inside)
        ramp_wait += len(outside)
        ramp_served = min(4 - len(mainline), len(inside))
        for kind in mainline:
            completed[kind] += 1
        for _ in range(ramp_served):
            completed[inside.popleft()] += 1
        if mainline or ramp_served:
            last_exit = t + 1
        assert arrived == sum(completed) + len(outside) + len(inside)

    assert completed == [8, 8] and not outside and not inside
    return network_time, ramp_wait, network_time + ramp_wait, last_exit


def main():
    horizon = 71
    baseline = measure(None, horizon)
    assert baseline == (28, 0, 28, 4)
    print('Common horizon:', horizon, 'slots; all runs discharge 8 vehicles of each class and leave zero backlog.')
    print('Columns: in-network vehicle-slots, upstream vehicle-slots, whole-system vehicle-slots, final departure slot')
    print('Open meter:', baseline)
    for period in (1, 2, 10):
        metered = measure(period, horizon)
        assert metered == (16, 28 * period, 16 + 28 * period, 1 + 7 * period)
        reduction = Fraction(baseline[0] - metered[0], baseline[0])
        extra = metered[2] - baseline[2]
        assert reduction == Fraction(3, 7) and extra > 0
        print(f'Meter every {period} slot(s): {metered}; in-network reduction = {reduction}; whole-system increase = {extra} vehicle-slots')


if __name__ == '__main__':
    main()
