from collections import Counter
from fractions import Fraction


def audit(label, placement):
    n = len(placement)
    assert sorted(placement) == list(range(n))
    assert n % 4 == 0
    # Two nonblocking switches, each with n/2 endpoints. Each endpoint
    # can send and receive one unit per slot. The inter-switch link
    # carries one unit per direction per slot. There is no extra latency.
    switch = {rank: port // (n // 2) for port, rank in enumerate(placement)}
    # Fixed logical workload: each adjacent pair exchanges one unit.
    messages = [(rank, rank ^ 1) for rank in range(n)]
    sends = Counter(src for src, dst in messages)
    receives = Counter(dst for src, dst in messages)
    endpoint_bound = max(max(sends.values()), max(receives.values()))
    cut_load = Counter()
    schedule = []
    for src, dst in messages:
        a, b = switch[src], switch[dst]
        if a == b:
            slot = 0
        else:
            slot = cut_load[a, b]
            cut_load[a, b] += 1
        while len(schedule) <= slot:
            schedule.append([])
        schedule[slot].append((src, dst))

    delivered = Counter()
    for batch in schedule:
        assert len({src for src, dst in batch}) == len(batch)
        assert len({dst for src, dst in batch}) == len(batch)
        directed_load = Counter((switch[src], switch[dst]) for src, dst in batch
                                if switch[src] != switch[dst])
        assert all(units <= 1 for units in directed_load.values())
        delivered.update(batch)
    assert delivered == Counter(messages)
    lower_bound = max(endpoint_bound, cut_load[0, 1], cut_load[1, 0])
    assert len(schedule) == lower_bound
    rate = Fraction(n, len(schedule))
    print(f'{label}: messages={n}, endpoint bound={endpoint_bound}, '
          f'directed cut loads=({cut_load[0, 1]}, {cut_load[1, 0]}), '
          f'exact optimum={len(schedule)} slots, batch rate={rate} units/slot')
    return len(schedule)


n = 16
colocated = audit('Colocated pairs', list(range(n)))
split = audit('Split pairs', list(range(0, n, 2)) + list(range(1, n, 2)))
assert (colocated, split) == (1, 8)
print(f'Exact completion-time ratio: {Fraction(split, colocated)}x')
print('The one-slot claim is true for the colocated mapping and false for the split mapping.')
