from itertools import permutations

initial = {'x': 1, 'y': 1}
# Each record gives a name, start time, commit time, reads, and writes.
transactions = (
    ('T1', 0, 2, {'y': 1}, {'x': 0}),
    ('T2', 1, 3, {'x': 1}, {'y': 0}),
)

snapshot_passes = 0
committed = []
final = initial.copy()
for name, start, commit, reads, writes in sorted(transactions, key=lambda t: t[2]):
    snapshot = initial.copy()
    conflict = False
    for _, _, prior_commit, _, prior_writes in committed:
        if prior_commit < start:
            snapshot.update(prior_writes)
        elif writes.keys() & prior_writes.keys():
            conflict = True
    observed = {key: snapshot[key] for key in reads}
    accepted = observed == reads and not conflict
    print(f'Snapshot check {name}: observed={observed}, write conflict={conflict}, accepted={accepted}')
    if accepted:
        snapshot_passes += 1
        committed.append((name, start, commit, reads, writes))
        final.update(writes)

serial_passes = 0
orders_checked = 0
for order in permutations(transactions):
    if any(a[1] > b[2] for i, a in enumerate(order) for b in order[i+1:]):
        continue
    orders_checked += 1
    state = initial.copy()
    mismatches = []
    for name, _, _, reads, writes in order:
        for key, expected in reads.items():
            if state[key] != expected:
                mismatches.append(f'{name} reads {key}={state[key]}, recorded {expected}')
        state.update(writes)
    serial_passes += not mismatches
    print('Serial order', tuple(t[0] for t in order), 'mismatches:', mismatches)

print(f'Snapshot isolation: {snapshot_passes}/{len(transactions)} commits accepted')
print(f'Strict serializability: {serial_passes}/{orders_checked} real-time-compatible orders reproduce the reads')
print(f'Invariant x+y >= 1: initial sum={sum(initial.values())}, final sum={sum(final.values())}')
assert (snapshot_passes, serial_passes, orders_checked) == (2, 0, 2)
assert sum(initial.values()) == 2 and sum(final.values()) == 0
