from collections import Counter
from itertools import combinations, product

# Both queries return x. Each pair of variables is one atom of R.
Q1 = (('x', 'y'),)
Q2 = (('x', 'y'), ('x', 'z'))


def head_preserving_map(source, target):
    source_vars = sorted({v for atom in source for v in atom})
    target_vars = sorted({v for atom in target for v in atom})
    for images in product(target_vars, repeat=len(source_vars)):
        mapping = dict(zip(source_vars, images, strict=True))
        if mapping['x'] == 'x' and all(
            tuple(mapping[v] for v in atom) in target for atom in source
        ):
            return mapping
    return None


def multiplicities(query, rows):
    out = Counter()
    for chosen in product(rows, repeat=len(query)):
        binding = {}
        consistent = True
        for atom, row in zip(query, chosen, strict=True):
            for var, value in zip(atom, row, strict=True):
                if binding.setdefault(var, value) != value:
                    consistent = False
        if consistent:
            out[binding['x']] += 1
    return out


# Two head-preserving homomorphisms certify equivalence on all set instances.
forward = head_preserving_map(Q1, Q2)
backward = head_preserving_map(Q2, Q1)
assert forward is not None and backward is not None
print(f'Universal set-equivalence certificate: Q1 to Q2 {forward}; Q2 to Q1 {backward}')

universe = tuple(product(range(2), repeat=2))
checked = 0
first_mismatch_size = None
for size in range(len(universe) + 1):
    for rows in combinations(universe, size):
        a = multiplicities(Q1, rows)
        b = multiplicities(Q2, rows)
        assert set(a) == set(b)
        if a != b and first_mismatch_size is None:
            first_mismatch_size = size
        checked += 1
assert checked == 16 and first_mismatch_size == 2
print(f'Set outputs agree on all {checked} small instances; first bag mismatch at {first_mismatch_size} rows')

for n in (2, 64):
    rows = tuple((0, y) for y in range(n))
    a = multiplicities(Q1, rows)
    b = multiplicities(Q2, rows)
    assert set(a) == set(b) == {0}
    assert a[0] == n and b[0] == n * n
    print(f'{n} distinct input rows: same set output {{0}}, bag counts Q1={a[0]}, Q2={b[0]}, ratio={b[0] // a[0]}x')
