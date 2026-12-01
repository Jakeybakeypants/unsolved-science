from itertools import combinations, permutations


def run(trace):
    counter = 0
    pending = {}
    outputs = {}
    for pid, op in trace:
        if op == 'atomic':
            counter += 1
            outputs[pid] = counter
        elif op == 'read':
            pending[pid] = counter + 1
        else:
            counter = pending[pid]
            outputs[pid] = pending[pid]
    return outputs


def valid(outputs, participants):
    return (set(outputs) == set(participants)
            and sorted(outputs.values()) == list(range(1, len(participants) + 1)))


old_names = (101, 307, 809)
serial_total = serial_pass = atomic_total = atomic_pass = 0
pair_total = pair_fail = 0
witness = None
for size in (1, 2):
    for group in combinations(old_names, size):
        for order in permutations(group):
            serial = tuple((pid, op) for pid in order for op in ('read', 'write'))
            atomic = tuple((pid, 'atomic') for pid in order)
            serial_total += 1
            serial_pass += valid(run(serial), group)
            atomic_total += 1
            atomic_pass += valid(run(atomic), group)
        if size == 2:
            events = tuple((pid, op) for pid in group for op in ('read', 'write'))
            for trace in permutations(events):
                if any(trace.index((pid, 'read')) > trace.index((pid, 'write')) for pid in group):
                    continue
                pair_total += 1
                outputs = run(trace)
                if not valid(outputs, group):
                    assert len(outputs) == 2 and set(outputs.values()) == {1}
                    pair_fail += 1
                    if witness is None:
                        witness = (trace, outputs)

assert (serial_pass, serial_total, atomic_pass, atomic_total, pair_fail, pair_total) == (9, 9, 9, 9, 12, 18)
print(f'Split read/write, exhaustive serial check: {serial_pass}/{serial_total} pass')
print(f'Atomic increment, exhaustive operation orders: {atomic_pass}/{atomic_total} pass')
print(f'Split read/write, exhaustive two-participant interleavings: {pair_fail}/{pair_total} produce duplicate names')
print('Collision witness:', witness)
