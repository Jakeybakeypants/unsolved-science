from collections import Counter
from itertools import combinations, product
from math import prod


def audit(rank):
    # Encode S3 as rotations a and reflections b, with code a + 3*b.
    def mul6(x, y):
        a, b = x % 3, x // 3
        c, d = y % 3, y // 3
        return (a + (-1 if b else 1) * c) % 3 + 3 * (b ^ d)

    group = tuple(product(range(6), repeat=rank))
    one = (0,) * rank

    def mul(x, y):
        return tuple(mul6(a, b) for a, b in zip(x, y))

    inv = {x: next(y for y in group if mul(x, y) == one) for x in group}
    conj = {g: {x: mul(mul(g, x), inv[g]) for x in group} for g in group}
    involutions = [x for x in group if x != one and mul(x, x) == one]
    # Sylow 2-subgroups have order at most four and are elementary abelian.
    psubs = {frozenset((one,))}
    psubs.update(frozenset((one, x)) for x in involutions)
    for x, y in combinations(involutions, 2):
        if mul(x, y) == mul(y, x):
            psubs.add(frozenset((one, x, y, mul(x, y))))

    images = {p: {g: tuple(sorted(conj[g][x] for x in p)) for g in group} for p in psubs}
    normalizers = {p: frozenset(g for g in group if images[p][g] == tuple(sorted(p))) for p in psubs}

    def core(h):
        return max((p for p in psubs if p <= h and h <= normalizers[p]), key=len)

    whole = frozenset(group)
    root = core(whole)
    assert root == frozenset((one,))
    classes = {}
    for x in group:
        key = tuple(0 if a == 0 else 1 if a < 3 else 2 for a in x)
        classes.setdefault(key, set()).add(x)

    def char(kind, x):
        if kind == 0:
            return 1
        if kind == 1:
            return -1 if x >= 3 else 1
        return (2 if x == 0 else -1) if x < 3 else 0

    def block_counts(h):
        factors = [sorted({x[i] for x in h}) for i in range(rank)]
        assert len(h) == prod(map(len, factors))
        assert all(len(f) in (2, 6) for f in factors)
        counts = Counter()
        for kinds in product(*(range(3 if len(f) == 6 else 2) for f in factors)):
            degree = prod(char(k, 0) for k in kinds)
            matches = True
            for c in classes.values():
                value = sum(prod(char(k, a) for k, a in zip(kinds, x)) for x in c & h)
                central, remainder = divmod(value, degree)
                assert remainder == 0
                # Brauer block induction: compare local central characters on
                # intersected class sums with the global principal character.
                if central % 2 != len(c) % 2:
                    matches = False
                    break
            if matches:
                quotient, remainder = divmod(len(h), degree)
                assert remainder == 0
                defect = (quotient & -quotient).bit_length() - 1
                counts[defect] += 1
        return counts

    seen = set()
    chain_counts = Counter()
    rows = Counter()

    def visit(chain, h):
        key = min(tuple(images[p][g] for p in chain) for g in group)
        if key in seen:
            return
        seen.add(key)
        length = len(chain) - 1
        chain_counts[length] += 1
        for defect, count in block_counts(h).items():
            rows[length, defect] += count
        for p in psubs:
            if chain[-1] < p <= h:
                nxt = h & normalizers[p]
                if core(nxt) == p:
                    visit(chain + (p,), nxt)

    visit((root,), whole)
    assert set(d for _, d in rows) == {rank}
    masses = [rows[length, rank] for length in range(rank + 1)]
    orbit_counts = [chain_counts[length] for length in range(rank + 1)]
    assert orbit_counts == ([1, 1] if rank == 1 else [1, 3, 2])
    assert masses == ([2, 2] if rank == 1 else [4, 12, 8])
    short = masses[0] - masses[1]
    full = sum((-1)**i * count for i, count in enumerate(masses))
    print(f'S3^{rank}, p=2, principal block, defect={rank}')
    print(f'  chain orbits by length: {orbit_counts}')
    print(f'  character counts by length: {masses}')
    print(f'  length-at-most-one residual: {short}; full residual: {full}')
    assert full == 0 and short == (0 if rank == 1 else -8)


if __name__ == '__main__':
    audit(1)
    audit(2)
    print('Exact agreement on S3 does not certify the subgroup-only rule: it fails on S3 x S3.')
