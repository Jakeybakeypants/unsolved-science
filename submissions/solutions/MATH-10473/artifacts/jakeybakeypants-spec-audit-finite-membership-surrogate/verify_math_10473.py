from itertools import permutations


def preserves_membership(rows, p):
    n = len(rows)
    return all(
        ((rows[y] >> x) & 1) == ((rows[p[y]] >> p[x]) & 1)
        for x in range(n) for y in range(n)
    )


def foundation_witness(rows):
    for subset in range(1, 1 << len(rows)):
        if all(rows[y] & subset for y in range(len(rows)) if subset & (1 << y)):
            return subset
    return None


def main():
    n = 4
    # Bit x in rows[y] represents x in y. Each node contains its predecessor.
    rows = tuple(1 << ((y - 1) % n) for y in range(n))
    p = tuple((x + 1) % n for x in range(n))
    identity = tuple(range(n))
    moved = sum(x != p[x] for x in range(n))
    witness = foundation_witness(rows)
    assert sorted(p) == list(range(n))
    assert moved == n and len(set(rows)) == n
    assert preserves_membership(rows, p)
    assert witness == (1 << n) - 1
    print(f'Exact surrogate: {n*n}/{n*n} membership truth values preserved; {moved}/{n} nodes moved; {len(set(rows))}/{n} distinct predecessor sets.')
    print('A bijective relation-preserving map is an automorphism, hence preserves every first-order formula by induction, not just a sampled formula suite.')
    print(f'Foundation fails: the witness subset has {witness.bit_count()} nodes and no membership-minimal node.')
    print('Pairwise distinct predecessor sets provide Extensionality, not a model of ZF or a certificate about V.')

    nonidentity = tuple(q for q in permutations(range(n)) if q != identity)
    extensional_count = 0
    well_founded_count = 0
    nonrigid_count = 0
    for candidate in permutations(range(1 << n), n):
        extensional_count += 1
        if foundation_witness(candidate) is not None:
            continue
        well_founded_count += 1
        nonrigid_count += any(preserves_membership(candidate, q) for q in nonidentity)
    assert extensional_count == 16 * 15 * 14 * 13
    assert well_founded_count > 0 and nonrigid_count == 0
    print(f'Exhaustive contrast: among {extensional_count} labeled extensional four-node relations, {well_founded_count} are well-founded, and {nonrigid_count} of those have a nonidentity elementary self-embedding.')
    print('Neither finite result decides the universe-level question.')


if __name__ == '__main__':
    main()
