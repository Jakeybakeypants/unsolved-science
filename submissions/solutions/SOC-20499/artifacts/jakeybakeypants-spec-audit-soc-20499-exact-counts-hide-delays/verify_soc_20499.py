from fractions import Fraction


def simulate(arrivals, lifo):
    waiting = []
    next_job = 0
    departures = [0] * len(arrivals)
    for start in range(arrivals[-1], arrivals[-1] + len(arrivals)):
        while next_job < len(arrivals) and arrivals[next_job] <= start:
            waiting.append(next_job)
            next_job += 1
        job = waiting.pop() if lifo else waiting.pop(0)
        departures[job] = start + 1
    return departures


arrivals = list(range(1000))
first_in = simulate(arrivals, lifo=False)
last_in = simulate(arrivals, lifo=True)
assert sorted(first_in) == sorted(last_in)
assert all(departure > arrival for departure, arrival in zip(first_in, arrivals))
assert all(departure > arrival for departure, arrival in zip(last_in, arrivals))
assert first_in != last_in
print('Identical aggregate departure counts at every tick')
print(f'Customer departure times changed: {sum(a != b for a, b in zip(first_in, last_in))}/{len(arrivals)}')
for name, departures, expected_misses in [('FIFO', first_in, 0), ('LIFO', last_in, 250)]:
    sojourns = [departure - arrival for departure, arrival in zip(departures, arrivals)]
    mean = Fraction(sum(sojourns), len(sojourns))
    misses = sum(delay > 1500 for delay in sojourns)
    assert mean == 1000 and misses == expected_misses
    print(f'{name}: mean sojourn {mean}, maximum {max(sojourns)}, deadline miss rate {Fraction(misses, len(sojourns))}')