from itertools import combinations


def partitions(n):
    # Restricted-growth strings encode set partitions without duplicates.
    if n == 1:
        yield (0,)
        return
    for p in partitions(n - 1):
        for label in range(max(p) + 2):
            yield p + (label,)


def is_chain_congruence(p):
    # For commutative binary operations, compatibility in one argument
    # with the other held fixed implies compatibility in both arguments.
    for a, b in combinations(range(len(p)), 2):
        if p[a] != p[b]:
            continue
        for t in range(len(p)):
            if p[min(a, t)] != p[min(b, t)]:
                return False
            if p[max(a, t)] != p[max(b, t)]:
                return False
    return True


def refines(p, q):
    return all(p[a] != p[b] or q[a] == q[b]
               for a, b in combinations(range(len(p)), 2))


def merged_edges(p):
    return sum(1 << i for i in range(len(p) - 1) if p[i] == p[i + 1])


def main():
    for k in range(2, 6):
        # B_k has a strict chain of k+1 elements. Each strict coarsening
        # of a partition reduces the block count, so on n points any
        # partition chain has at most n elements, regardless of signature.
        assert all(n < k + 1 for n in range(1, k + 1))
        congruences = [p for p in partitions(k + 1) if is_chain_congruence(p)]
        masks = {p: merged_edges(p) for p in congruences}
        assert len(congruences) == 1 << k
        assert set(masks.values()) == set(range(1 << k))
        for p in congruences:
            for q in congruences:
                assert refines(p, q) == ((masks[p] & masks[q]) == masks[p])
        print(f'B_{k}: {1 << k} elements; required chain length {k + 1}. '
              f'Carriers of size <= {k} cannot represent it; '
              f'min/max on {k + 1} points has {len(congruences)} congruences '
              f'and its congruence order is exactly B_{k}.')


if __name__ == '__main__':
    main()
