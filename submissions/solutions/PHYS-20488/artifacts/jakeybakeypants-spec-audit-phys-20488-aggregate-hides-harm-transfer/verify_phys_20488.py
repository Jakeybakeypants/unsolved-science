from itertools import product

POPULATION = (90, 10)
BASELINE = (18, 6)
HARM_TRANSFER = (9, 7)
SHARED_IMPROVEMENT = (14, 2)
SCENARIOS = tuple(product(range(4), repeat=2))


def simulate(policy):
    rows = tuple((policy[0] + 2 * x, policy[1] + y) for x, y in SCENARIOS)
    assert all(0 <= harm <= size for row in rows for harm, size in zip(row, POPULATION))
    return rows


def aggregate_trace(rows):
    return tuple(sum(row) for row in rows)


baseline = simulate(BASELINE)
transfer = simulate(HARM_TRANSFER)
shared = simulate(SHARED_IMPROVEMENT)
base_trace = aggregate_trace(baseline)
transfer_trace = aggregate_trace(transfer)
shared_trace = aggregate_trace(shared)
assert transfer_trace == shared_trace
assert all(b - t == 8 for b, t in zip(base_trace, transfer_trace))
assert all(t[1] - b[1] == 1 for b, t in zip(baseline, transfer))
assert all(s[0] < b[0] and s[1] < b[1] for b, s in zip(baseline, shared))
assert all(s[1] - b[1] == -4 for b, s in zip(baseline, shared))

print(f'Scenarios with exactly identical candidate aggregate scores: {len(SCENARIOS)}')
print(f'Mean harmed: baseline {sum(base_trace) / len(SCENARIOS):.1f}, each candidate {sum(transfer_trace) / len(SCENARIOS):.1f}')
print('Each candidate prevents exactly 8 net harms per 100 people in every scenario.')
for label, rows in [('Harm transfer', transfer), ('Shared improvement', shared)]:
    delta = (rows[0][1] - baseline[0][1]) * 100 / POPULATION[1]
    print(f'{label}: smaller-group harm rate changes by {delta:+.0f} percentage points in every scenario.')
