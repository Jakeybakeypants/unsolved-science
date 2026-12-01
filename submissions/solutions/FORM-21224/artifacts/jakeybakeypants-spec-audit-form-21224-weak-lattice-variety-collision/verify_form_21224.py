from itertools import combinations_with_replacement

CARRIER = tuple(range(4))
IDENTITY = CARRIER
ROTATION = (1, 2, 3, 0)
REFLECTION = (0, 3, 2, 1)
ALGEBRA_A = (ROTATION, IDENTITY)
ALGEBRA_B = (ROTATION, REFLECTION)


def partial_equivalences():
    pairs = tuple(combinations_with_replacement(CARRIER, 2))
    for mask in range(1 << len(pairs)):
        relation = set()
        for index, (x, y) in enumerate(pairs):
            if mask & (1 << index):
                relation.update(((x, y), (y, x)))
        if all((x, z) in relation for x, y in relation
               for middle, z in relation if y == middle):
            yield frozenset(relation)


def weak_congruences(candidates, operations):
    return {relation for relation in candidates
            if all((op[x], op[y]) in relation
                   for op in operations for x, y in relation)}


def unary_term_operations(operations):
    terms = {IDENTITY}
    while True:
        extended = terms | {tuple(op[value] for value in term)
                            for op in operations for term in terms}
        if extended == terms:
            return terms
        terms = extended


def main():
    candidates = tuple(partial_equivalences())
    lattice_a = weak_congruences(candidates, ALGEBRA_A)
    lattice_b = weak_congruences(candidates, ALGEBRA_B)
    assert len(candidates) == 52
    assert lattice_a == lattice_b
    chain = sorted(lattice_a, key=len)
    sizes = [len(relation) for relation in chain]
    assert sizes == [0, 4, 8, 16]
    assert all(lower < upper for lower, upper in zip(chain, chain[1:]))

    term_counts = [len(unary_term_operations(algebra))
                   for algebra in (ALGEBRA_A, ALGEBRA_B)]
    assert term_counts == [4, 8]
    assert all(ALGEBRA_A[1][x] == x for x in CARRIER)
    assert ALGEBRA_B[1][1] == 3

    print(f'Enumerated {len(candidates)} partial equivalence relations.')
    print(f'Weak congruence lattices coincide as labeled relations: {len(chain)} elements.')
    print(f'Pair counts along their common inclusion chain: {sizes}.')
    print(f'Unary term operation counts for A and B: {term_counts}.')
    print('The identity g(x) = x holds in A and fails in B at x = 1, where g(1) = 3.')
    print('The generated varieties differ despite exact equality of the weak congruence lattices.')


if __name__ == '__main__':
    main()
