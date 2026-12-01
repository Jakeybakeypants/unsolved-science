from itertools import product


def simultaneous(state):
    a, b = state
    return (b, a)


def single_update(state, node):
    a, b = state
    return (b, b) if node == 0 else (a, a)


def consensus(state):
    return state[0] == state[1]


def reachable_cycle(start):
    seen = {}
    trace = []
    state = start
    while state not in seen:
        seen[state] = len(trace)
        trace.append(state)
        state = simultaneous(state)
    return trace[seen[state]:]


def main():
    states = list(product((0, 1), repeat=2))
    # Under serial scheduling, check both possible first updates and closure.
    serial_passes = sum(all(consensus(single_update(s, i)) for i in range(2)) for s in states)
    assert all(single_update(s, i) == s for s in states if consensus(s) for i in range(2))
    # For a finite deterministic system, its reachable cycle decides eventual permanence.
    simultaneous_passes = sum(all(map(consensus, reachable_cycle(s))) for s in states)
    witness = (0, 1)
    cycle = reachable_cycle(witness)
    assert cycle == [(0, 1), (1, 0)]
    assert (serial_passes, simultaneous_passes) == (4, 2)
    print(f'Serial updates: permanent consensus within one update for {serial_passes}/{len(states)} initial states, regardless of which node updates first.')
    print(f'Simultaneous updates: eventual permanent consensus for {simultaneous_passes}/{len(states)} initial states.')
    print(f'Exact counterexample: initial state {witness} enters cycle {cycle} of period {len(cycle)}; both nodes update every tick.')


if __name__ == '__main__':
    main()
