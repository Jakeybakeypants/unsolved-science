from itertools import combinations


def is_sunflower(triple):
    a, b, c = triple
    return (a & b) == (a & c) == (b & c)


def main():
    threshold = 2**2
    edges = tuple(map(frozenset, combinations(range(4), 2)))
    families = tuple(combinations(edges, threshold + 1))
    failures = sum(not any(map(is_sunflower, combinations(family, 3))) for family in families)
    assert len(families) == 6 and failures == 0
    print(f'Four-element ground set: {len(families)} five-edge families checked, {failures} failures. Every larger family contains a five-edge subfamily.')

    witness = tuple(
        frozenset(edge)
        for triangle in ((0, 1, 2), (3, 4, 5))
        for edge in combinations(triangle, 2)
    )
    triples = tuple(combinations(witness, 3))
    sunflower_count = sum(map(is_sunflower, triples))
    assert len(set(witness)) == 6 and all(len(edge) == 2 for edge in witness)
    assert len(witness) > threshold and len(triples) == 20 and sunflower_count == 0
    print(f'Six-element ground set: {len(witness)} edges exceed 2^2 = {threshold}, with {sunflower_count} sunflowers among {len(triples)} triples.')


if __name__ == '__main__':
    main()
