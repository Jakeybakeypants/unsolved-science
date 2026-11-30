from itertools import combinations


def main():
    members = {2**exponent for exponent in range(16)}
    endpoint_pairs = list(combinations(sorted(members), 2))
    positive_step_triples = [
        (first, (first + last) // 2, last)
        for first, last in endpoint_pairs
        if (first + last) % 2 == 0 and (first + last) // 2 in members
    ]
    assert len(endpoint_pairs) == 120
    assert not positive_step_triples
    print(f'Positive-step 3-term progressions: {len(positive_step_triples)} across {len(endpoint_pairs)} endpoint pairs')
    for length in (3, 10, 1000):
        start, step = min(members), 0
        witness = tuple(start + index * step for index in range(length))
        assert len(witness) == length and all(term in members for term in witness)
        assert len(set(witness)) == 1
        print(f'Zero-step witness: length={length}, distinct members={len(set(witness))}, common difference={step}')


if __name__ == '__main__':
    main()
