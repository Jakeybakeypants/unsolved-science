from collections import defaultdict


def step(clock, request, horizon, stalls):
    ack = request and not (stalls and clock == horizon)
    return min(clock + 1, horizon), ack


def matching_prefix_counts(horizon):
    pairs = {(0, 0): 1}
    counts = []
    for _ in range(horizon + 1):
        next_pairs = defaultdict(int)
        for (left, right), count in pairs.items():
            for request in (False, True):
                a, ack_a = step(left, request, horizon, False)
                b, ack_b = step(right, request, horizon, True)
                if ack_a == ack_b:
                    next_pairs[a, b] += count
        pairs = next_pairs
        counts.append(sum(pairs.values()))
    return counts


def check_unbounded(horizon, stalls):
    initial = (0, False)
    todo = [initial]
    edges = {}
    spurious = 0
    while todo:
        state = todo.pop()
        if state in edges:
            continue
        clock, pending = state
        edges[state] = []
        for request in (False, True):
            next_clock, ack = step(clock, request, horizon, stalls)
            spurious += int(ack and not request)
            target = (next_clock, (pending or request) and not ack)
            edges[state].append(target)
            if target not in edges:
                todo.append(target)
    # A finite graph admits an infinite pending run exactly when this set is nonempty.
    live = {state for state in edges if state[1]}
    while True:
        retained = {state for state in live if any(t in live for t in edges[state])}
        if retained == live:
            return len(edges), spurious, len(live)
        live = retained


if __name__ == '__main__':
    h = 32
    counts = matching_prefix_counts(h)
    assert counts[:h] == [2 ** k for k in range(1, h + 1)]
    assert counts[h] == 2 ** h
    print(f'Through {h} ticks: all {counts[h - 1]} of {2 ** h} input traces agree')
    print(f'At tick {h + 1}: {2 ** (h + 1) - counts[h]} of {2 ** (h + 1)} input traces disagree')
    for stalls, label in ((False, 'responsive'), (True, 'stalling')):
        states, spurious, forever_pending = check_unbounded(h, stalls)
        assert spurious == 0
        assert forever_pending == int(stalls)
        print(f'{label}: {states} reachable monitor states, {spurious} spurious-ack edges, {forever_pending} states admitting an infinite pending run')
    print(f'Liveness counterexample: idle for {h} ticks, request once, then idle forever; the request remains unanswered')
