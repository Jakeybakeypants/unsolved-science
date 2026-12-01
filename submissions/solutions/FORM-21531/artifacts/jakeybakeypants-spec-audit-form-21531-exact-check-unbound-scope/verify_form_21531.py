from collections import deque

CAPACITY = 65_536
HORIZON = 1_024


def reachability(extra_slot, horizon=None):
    limit = CAPACITY + extra_slot
    earliest = {0: 0}
    pending = deque([0])
    first_overflow = None
    while pending:
        size = pending.popleft()
        depth = earliest[size]
        if size > CAPACITY and first_overflow is None:
            first_overflow = depth
        if depth == horizon:
            continue
        enqueue = size + 1 if size < limit else size
        dequeue = size - 1 if size > 0 else 0
        for next_size in (enqueue, dequeue):
            if next_size not in earliest:
                earliest[next_size] = depth + 1
                pending.append(next_size)
    return earliest, first_overflow


def main():
    bounded_reference, ref_bounded_overflow = reachability(0, HORIZON)
    bounded_candidate, cand_bounded_overflow = reachability(1, HORIZON)
    full_reference, ref_overflow = reachability(0)
    full_candidate, cand_overflow = reachability(1)
    assert bounded_reference == bounded_candidate
    assert len(bounded_candidate) == HORIZON + 1
    assert ref_bounded_overflow is None and cand_bounded_overflow is None
    assert len(full_reference) == CAPACITY + 1 and ref_overflow is None
    assert len(full_candidate) == CAPACITY + 2
    assert cand_overflow == CAPACITY + 1
    assert max(full_candidate) == CAPACITY + 1
    print(f'Bounded claim: no overflow on any trace of length at most {HORIZON}.')
    print(f'Both models satisfy it exactly: {len(bounded_candidate)} reachable occupancies each, with identical minimum depths.')
    print(f'This includes all 2^{HORIZON} operation sequences of length {HORIZON}; no sampling or floating point is used.')
    print(f'Unbounded reference: closed reachable set of {len(full_reference)} occupancies, no overflow.')
    print(f'Unbounded candidate: {len(full_candidate)} reachable occupancies, first overflow at operation {cand_overflow}.')
    print(f'Shortest witness: {cand_overflow} consecutive enqueues reach occupancy {max(full_candidate)} with declared capacity {CAPACITY}.')
    print('The candidate is unchanged: changing only the trace quantifier changes the exact verdict.')


if __name__ == '__main__':
    main()
