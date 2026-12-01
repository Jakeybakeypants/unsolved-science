from itertools import product

# Synthetic cases: high societal impact, long horizon, cross-sector coordination.
# The anchors model clear cases, not labels extracted from the source paper.
states = list(product((0, 1), repeat=3))
anchors = {s: int(s == (1, 1, 1)) for s in states
           if s[0] == 0 or s[1] == s[2]}
disputed = [s for s in states if s not in anchors]

def monotone(rule):
    return all(rule[a] <= rule[b] for a in states for b in states
               if all(x <= y for x, y in zip(a, b)))

compatible = []
for labels in product((0, 1), repeat=len(disputed)):
    rule = anchors | dict(zip(disputed, labels))
    if monotone(rule):
        compatible.append(rule)

by_horizon = {s: s[0] * s[1] for s in states}
by_coordination = {s: s[0] * s[2] for s in states}
assert by_horizon in compatible and by_coordination in compatible
assert len(compatible) == 4
assert sum(by_horizon.values()) == sum(by_coordination.values()) == 2
for name, rule in [('Horizon rule', by_horizon), ('Coordination rule', by_coordination)]:
    hits = sum(rule[s] == label for s, label in anchors.items())
    assert hits == len(anchors)
    print(f'{name}: {hits}/{len(anchors)} reviewed anchors correct; {sum(rule.values())}/{len(states)} profiles classified positive')

print(f'Monotone boundaries consistent with every anchor: {len(compatible)}')
for s in disputed:
    print(f'Profile {s}: horizon={by_horizon[s]}, coordination={by_coordination[s]}')
flips = sum(by_horizon[s] != by_coordination[s] for s in states)
assert flips == len(disputed) == 2
print(f'Disagreement: {flips}/{len(states)} of all profiles; {flips}/{len(disputed)} of disputed profiles')

# Sharp minimax error for deterministic classifiers under uniform profile weights.
minimax = min(max(sum(p != truth[s] for p, s in zip(pred, states))
                  for truth in compatible)
              for pred in product((0, 1), repeat=len(states)))
assert minimax == 2
print(f'Best guaranteed accuracy across all compatible boundaries: {len(states) - minimax}/{len(states)}')
