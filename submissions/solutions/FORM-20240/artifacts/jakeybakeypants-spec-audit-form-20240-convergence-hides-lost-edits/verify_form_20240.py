from itertools import combinations, permutations, product

WRITES = tuple(range(4))
EDGES = tuple(combinations(WRITES, 2))
ORDERS = tuple(permutations(WRITES))


def ancestors(mask):
    prior = [set() for _ in WRITES]
    for i, (older, newer) in enumerate(EDGES):
        if mask & (1 << i):
            prior[newer].add(older)
    for newer in WRITES:
        for older in tuple(prior[newer]):
            prior[newer].update(prior[older])
    return prior


def last_writer(order):
    winner = -1
    for write in order:
        winner = max(winner, write)
    return frozenset((winner,))


def conflict_preserving(order, prior):
    live = set()
    for write in order:
        if not any(write in prior[other] for other in live):
            live.difference_update(prior[write])
            live.add(write)
    return frozenset(live)


def main():
    total = lww_converged = mv_converged = 0
    chain_fixtures = chain_agreements = 0
    conflict_pairs = lww_preserved = mv_preserved = 0
    missing_lww = missing_mv = 0
    for mask in range(1 << len(EDGES)):
        prior = ancestors(mask)
        expected = frozenset(set(WRITES).difference(set().union(*prior)))
        chain = sum(map(len, prior)) == len(EDGES)
        left = [last_writer(order) for order in ORDERS]
        right = [conflict_preserving(order, prior) for order in ORDERS]
        if chain:
            chain_fixtures += 1
            chain_agreements += all(a == b == expected for a, b in zip(left, right))
        for (a1, b1), (a2, b2) in product(zip(left, right), repeat=2):
            total += 1
            lww_converged += a1 == a2
            mv_converged += b1 == b2
            if len(expected) > 1:
                conflict_pairs += 1
                lww_preserved += a1 == a2 == expected
                mv_preserved += b1 == b2 == expected
                missing_lww += len(expected - a1) + len(expected - a2)
                missing_mv += len(expected - b1) + len(expected - b2)
    assert total == lww_converged == mv_converged == 36864
    assert chain_fixtures == chain_agreements == 8
    assert conflict_pairs > 0 and lww_preserved == 0 and mv_preserved == conflict_pairs
    assert missing_lww > 0 and missing_mv == 0
    print(f'Exact convergence: last-writer {lww_converged}/{total}; conflict-preserving {mv_converged}/{total}')
    print(f'Agreement with sequential overwrite on total-order fixtures: {chain_agreements}/{chain_fixtures}')
    print(f'Both replicas retain every maximal write on conflict cases: last-writer {lww_preserved}/{conflict_pairs}; conflict-preserving {mv_preserved}/{conflict_pairs}')
    print(f'Missing maximal write instances across replica-pair trials: last-writer {missing_lww}; conflict-preserving {missing_mv}')
    print(f'All writes concurrent: last-writer {sorted(last_writer(WRITES))}; conflict-preserving {sorted(conflict_preserving(WRITES, ancestors(0)))}')


if __name__ == '__main__':
    main()
