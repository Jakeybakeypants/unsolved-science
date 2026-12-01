from collections import deque

HORIZON = 64
BAD = HORIZON + 1


def make_system(delay_violation):
    transitions = [(0, state + 1) for state in range(HORIZON)]
    transitions.append((0, BAD if delay_violation else HORIZON))
    transitions.append((BAD, BAD))
    return transitions


def exact_layers(transitions, horizon):
    counts = [1] + [0] * BAD
    layers = [tuple(counts)]
    for depth in range(1, horizon + 1):
        next_counts = [0] * len(transitions)
        for state, count in enumerate(counts):
            for target in transitions[state]:
                next_counts[target] += count
        assert sum(next_counts) == 1 << depth
        layers.append(tuple(next_counts))
        counts = next_counts
    return layers


def shortest_bad_trace(transitions):
    queue = deque([(0, '')])
    visited = {0}
    while queue:
        state, trace = queue.popleft()
        if state == BAD:
            return trace
        for bit, target in enumerate(transitions[state]):
            if target not in visited:
                visited.add(target)
                queue.append((target, trace + str(bit)))
    return None


safe = make_system(False)
unsafe = make_system(True)
a = exact_layers(safe, HORIZON + 1)
b = exact_layers(unsafe, HORIZON + 1)
assert a[:HORIZON + 1] == b[:HORIZON + 1]
assert all(layer[BAD] == 0 for layer in a[:HORIZON + 1])
assert (a[-1][BAD], b[-1][BAD]) == (0, 1)
assert shortest_bad_trace(safe) is None
witness = shortest_bad_trace(unsafe)
assert witness == '1' * (HORIZON + 1)
print(f'Both {len(safe)}-state systems pass exact safety through depth {HORIZON}.')
print(f'Input words counted per system over lengths 0 through {HORIZON}: {sum(map(sum, a[:HORIZON + 1])):,}')
print(f'At depth {HORIZON + 1}: safe system has 0 bad words; unsafe system has 1 of {sum(b[-1]):,}.')
print(f'Complete reachability: BAD is unreachable in the first system; shortest bad trace in the second has length {len(witness)}.')
