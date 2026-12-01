from itertools import combinations


def topologies(n):
    full = (1 << n) - 1
    for family in range(1 << (full - 1)):
        opens = {0, full}
        opens.update(s for s in range(1, full) if family & (1 << (s - 1)))
        if all((a | b) in opens and (a & b) in opens
               for a, b in combinations(opens, 2)):
            yield opens


def properties(n, opens):
    full = (1 << n) - 1
    points = [1 << i for i in range(n)]
    t1 = all((full ^ p) in opens for p in points)
    hausdorff = all(any((a & p) and (b & q) and not (a & b)
                        for a in opens for b in opens)
                    for p, q in combinations(points, 2))
    return t1, hausdorff


def main():
    total = [0, 0, 0]
    for n, expected in enumerate((4, 29, 355), start=2):
        rows = [properties(n, opens) for opens in topologies(n)]
        forward = sum(not t1 or h for t1, h in rows)
        reverse = sum(not h or t1 for t1, h in rows)
        assert len(rows) == expected and forward == reverse == expected
        total[0] += len(rows)
        total[1] += forward
        total[2] += reverse
        print(f'n={n}: {len(rows)} labeled topologies; T1 implies Hausdorff: {forward} pass; Hausdorff implies T1: {reverse} pass')
    assert total == [388, 388, 388]
    print(f'Exact finite totals: {total[1]}/{total[0]} versus {total[2]}/{total[0]}')
    # In any finite T1 space, each singleton is the finite intersection
    # of the complements of all other singletons. Thus the space is discrete.
    # For the cofinite topology on the naturals, singleton complements
    # are open, and any two nonempty opens intersect: for arbitrary finite
    # exclusions A and B, max(A union B union {-1}) + 1 belongs to both.
    a, b = {1, 3, 8}, {0, 2, 9}
    point = max(a | b | {-1}) + 1
    assert 0 not in a and 1 not in b and point not in a and point not in b
    print(f'Cofinite topology on the naturals: the sample neighborhoods of 0 and 1 intersect at {point}; the same witness rule works for every finite pair of exclusions.')
    print('Universal truth values: T1 implies Hausdorff = false; Hausdorff implies T1 = true. In a Hausdorff space, each point outside a singleton has an open neighborhood avoiding that singleton.')


if __name__ == '__main__':
    main()
