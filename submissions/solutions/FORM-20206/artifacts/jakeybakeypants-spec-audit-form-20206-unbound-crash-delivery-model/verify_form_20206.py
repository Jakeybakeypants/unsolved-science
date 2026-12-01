from itertools import product


def check(atomic_delivery):
    nodes = tuple(range(3))
    checked = 0
    failures = []
    for inputs in product((0, 1), repeat=len(nodes)):
        for crashed in (None, *nodes):
            survivors = tuple(p for p in nodes if p != crashed)
            if crashed is None:
                deliveries = ((),)
            elif atomic_delivery:
                deliveries = ((), survivors)
            else:
                deliveries = tuple(
                    tuple(p for p, delivered in zip(survivors, mask) if delivered)
                    for mask in product((0, 1), repeat=len(survivors))
                )
            for delivered_to in deliveries:
                decisions = {}
                for p in survivors:
                    received = [inputs[q] for q in survivors]
                    if p in delivered_to:
                        received.append(inputs[crashed])
                    decisions[p] = min(received)
                assert set(decisions) == set(survivors)
                assert all(value in inputs for value in decisions.values())
                checked += 1
                if len(set(decisions.values())) != 1:
                    failures.append((inputs, crashed, delivered_to, decisions))
    return checked, failures


def main():
    atomic_total, atomic_failures = check(True)
    partial_total, partial_failures = check(False)
    assert (atomic_total, len(atomic_failures)) == (56, 0)
    assert (partial_total, len(partial_failures)) == (104, 6)
    witness = ((0, 1, 1), 0, (1,), {1: 0, 2: 1})
    assert witness in partial_failures
    print('Atomic crash delivery: 56/56 exact cases satisfy agreement.')
    print('Partial crash delivery: 98/104 exact cases satisfy agreement.')
    print('Witness: inputs (0, 1, 1); process 0 crashes after sending only to process 1.')
    print('Survivor decisions: process 1 = 0, process 2 = 1.')
    print('Only the admissible crash deliveries changed; no sampling or approximation was used.')


if __name__ == '__main__':
    main()
