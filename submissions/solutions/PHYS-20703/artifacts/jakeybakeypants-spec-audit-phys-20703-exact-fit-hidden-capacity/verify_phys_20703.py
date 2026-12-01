from collections import deque
from fractions import Fraction


def simulate(arrivals, capacity):
    queue = deque()
    trace = []
    waits = []
    for slot in range(len(arrivals) + sum(arrivals)):
        incoming = arrivals[slot] if slot < len(arrivals) else 0
        queue.extend([slot] * incoming)
        served = min(capacity, len(queue))
        for _ in range(served):
            waits.append(slot - queue.popleft())
        trace.append((incoming, served, len(queue)))
        if slot + 1 >= len(arrivals) and not queue:
            break
    assert len(waits) == sum(arrivals)
    return trace, waits


def metrics(waits):
    return Fraction(sum(waits), len(waits)), max(waits), Fraction(sum(w > 2 for w in waits), len(waits))


baseline = (0, 1, 1, 0, 1, 0, 1, 1) * 8
observed = [(n, n, 0) for n in baseline]
fit_one = simulate(baseline, 1)
fit_four = simulate(baseline, 4)
assert fit_one == fit_four == (observed, [0] * sum(baseline))
print(f'Baseline: {len(observed)} slots, {sum(baseline)} flights, zero error for both capacities on every arrival, departure and backlog count, and every flight wait.')

stress = (12,)
for capacity, expected in ((1, (Fraction(11, 2), 11, Fraction(3, 4))), (4, (Fraction(1), 2, Fraction(0)))):
    trace, waits = simulate(stress, capacity)
    assert sum(row[1] for row in trace) == 12
    result = metrics(waits)
    assert result == expected
    mean, maximum, tail = result
    print(f'12-flight pulse, capacity {capacity}: 12 total departures, mean wait {mean} slots, max wait {maximum} slots, fraction waiting more than 2 slots {tail}.')
