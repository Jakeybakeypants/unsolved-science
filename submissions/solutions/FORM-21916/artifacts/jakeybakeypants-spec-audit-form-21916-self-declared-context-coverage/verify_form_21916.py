from fractions import Fraction

FIELDS = ('population', 'collection_period', 'sampling_frame', 'reuse_limit')
CONTEXTS = tuple(range(100))
REFERENCE = {(c, f): f'fixture-value-{c}-{f}' for c in CONTEXTS for f in FIELDS}
SPARSE = {key: value for key, value in REFERENCE.items() if key[0] == 0}


def coverage(evidence, scope):
    assert scope and set(scope) <= set(CONTEXTS)
    required = [(c, f) for c in sorted(set(scope)) for f in FIELDS]
    correct = sum(evidence.get(key) == REFERENCE[key] for key in required)
    return correct, len(required), Fraction(correct, len(required))


def main():
    full = coverage(REFERENCE, CONTEXTS)
    broad = coverage(SPARSE, CONTEXTS)
    narrowed = coverage(SPARSE, (0,))
    assert full == (400, 400, Fraction(1))
    assert broad == (4, 400, Fraction(1, 100))
    assert narrowed == (4, 4, Fraction(1))
    for label, (correct, required, score) in (
        ('Complete documentation, fixed scope', full),
        ('Sparse documentation, fixed scope', broad),
        ('Same sparse documentation, self-declared scope', narrowed),
    ):
        print(f'{label}: {correct}/{required} correct; exact score={score}; full-coverage pass={score == 1}')
    print(f'Score inflation from changing only the scope declaration: {narrowed[2] / broad[2]}x')
    print(f'Required facts still missing under the fixed scope: {broad[1] - broad[0]}')
    print('This fixture tests the specification ambiguity, not the pending adapter.')


if __name__ == '__main__':
    main()
