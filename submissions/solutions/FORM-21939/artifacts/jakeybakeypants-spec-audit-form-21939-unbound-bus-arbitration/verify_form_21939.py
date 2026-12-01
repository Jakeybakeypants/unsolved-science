PERIOD = 24
NAMES = ('short', 'long')
# Acquire, execute, restitute, relative deadline. One job per core.
TASKS = ((2, 2, 2, 13), (8, 2, 2, 18))


def simulate(priority):
    stage = [0, 0]
    restore_ready = [None, None]
    finish = [None, None]
    bus_free = 0
    trace = []
    choice_times = []
    for t in range(PERIOD):
        if t < bus_free:
            continue
        eligible = [j for j in priority if stage[j] == 0 or
                    (stage[j] == 1 and restore_ready[j] <= t)]
        if not eligible:
            continue
        if len(eligible) > 1:
            choice_times.append(t)
        j = eligible[0]
        acquire, execute, restore, _ = TASKS[j]
        if stage[j] == 0:
            bus_free = t + acquire
            trace.append((NAMES[j], 'A', t, bus_free))
            restore_ready[j] = bus_free + execute
            trace.append((NAMES[j], 'E', bus_free, restore_ready[j]))
        else:
            bus_free = t + restore
            trace.append((NAMES[j], 'R', t, bus_free))
            finish[j] = bus_free
        stage[j] += 1
    assert stage == [2, 2] and max(finish) < PERIOD
    assert choice_times == [0]
    lateness = tuple(finish[j] - TASKS[j][3] for j in range(2))
    return tuple(finish), lateness, trace


def main():
    results = [simulate(order) for order in ((0, 1), (1, 0))]
    assert results[0][:2] == ((12, 14), (-1, -4))
    assert results[1][:2] == ((14, 12), (1, -6))
    for label, (finish, lateness, trace) in zip(('short first', 'long first'), results):
        print(f'{label}: completion={finish}, signed lateness={lateness}, max={max(lateness):+d}')
        print('  phase intervals:', trace)
    passes = [max(lateness) <= 0 for _, lateness, _ in results]
    assert any(passes) and not all(passes)
    print('Exact deadline verdict: exists a legal arbitration = True; all legal arbitrations = False')
    print('Only the initial grant is a choice; later grants are forced. Both traces finish before the next release.')


if __name__ == '__main__':
    main()
