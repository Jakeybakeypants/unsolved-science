from itertools import product

SUBJECTS = ('she', 'he', 'they', 'we')
VERBS = ('read', 'check', 'move', 'open')
OBJECTS = ('files', 'doors', 'boxes', 'notes')
SINGULAR = {'she', 'he'}

# Head indices are one-based, with zero marking the root.
AUXILIARY_ROOT = (2, 0, 2, 3)
LEXICAL_ROOT = (3, 3, 0, 3)


def reference_sentence(subject, verb, obj):
    auxiliary = 'can' if subject in SINGULAR else 'could'
    return subject, auxiliary, verb, obj


def surface_score(heads, test_inputs, observed):
    # Both analyses use the same rule for linearization and word choice.
    assert sum(head == 0 for head in heads) == 1
    predictions = [reference_sentence(*item) for item in test_inputs]
    return sum(pred == ref for pred, ref in zip(predictions, observed)) / len(observed)


def main():
    # Entire subject-verb combinations are reserved for the test set.
    train, test = [], []
    for (i, subject), (j, verb), obj in product(enumerate(SUBJECTS), enumerate(VERBS), OBJECTS):
        split = test if (i + j) % 2 else train
        split.append((subject, verb, obj))
    assert {(s, v) for s, v, _ in train}.isdisjoint({(s, v) for s, v, _ in test})
    observed = [reference_sentence(*item) for item in test]
    aux_fit = surface_score(AUXILIARY_ROOT, test, observed)
    lex_fit = surface_score(LEXICAL_ROOT, test, observed)
    head_agreement = sum(a == b for a, b in zip(AUXILIARY_ROOT, LEXICAL_ROOT)) / len(AUXILIARY_ROOT)
    root_agreement = int(AUXILIARY_ROOT.index(0) == LEXICAL_ROOT.index(0))
    assert len(test) == 32 and aux_fit == lex_fit == 1.0
    assert head_agreement == 0.25 and root_agreement == 0
    print(f'Held-out sentences with unseen subject-verb combinations: {len(test)}')
    print(f'Auxiliary-root exact surface match: {aux_fit:.0%}')
    print(f'Lexical-root exact surface match: {lex_fit:.0%}')
    print(f'Token-head agreement between analyses, including root assignments: {head_agreement:.0%}')
    print(f'Root-token agreement between analyses: {root_agreement:.0%}')
    print('Synthetic counterexample: perfect surface prediction leaves the root choice unidentified.')


if __name__ == '__main__':
    main()
