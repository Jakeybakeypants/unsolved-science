from itertools import product


def share_rule(adequate_share, consent, substitute_order):
    return adequate_share


def consent_rule(adequate_share, consent, substitute_order):
    return adequate_share and (consent or substitute_order)


def accuracy(rule, examples):
    return sum(rule(*case) == expected for case, expected in examples) / len(examples)


def main():
    # The two rules are hypothetical legal interpretations. All other prerequisites are held satisfied.
    # The inputs record adequate share, other co-owner consent, and a qualifying substitute order.
    rules = (share_rule, consent_rule)
    cases = list(product((False, True), repeat=3))
    disputed = (True, False, False)
    screening = []
    for case in cases:
        if case != disputed:
            assert share_rule(*case) == consent_rule(*case)
            screening.append((case, share_rule(*case)))

    assert len(screening) == 7
    assert all(accuracy(rule, screening) == 1 for rule in rules)
    print('Both rules agree with all 7 of 7 shared screening labels.')
    print(f'Disputed case: adequate share, no consent, no substitute order. Outcomes = {[rule(*disputed) for rule in rules]}')
    for authority in rules:
        full_suite = [(case, authority(*case)) for case in cases]
        disputed_suite = [(disputed, authority(*disputed))]
        full_scores = tuple(accuracy(rule, full_suite) for rule in rules)
        disputed_scores = tuple(accuracy(rule, disputed_suite) for rule in rules)
        expected = (1, 0) if authority is share_rule else (0, 1)
        assert disputed_scores == expected
        assert sorted(full_scores) == [0.875, 1]
        print(f'Under {authority.__name__} labels, whole-suite scores: {full_scores[0]:.1%} and {full_scores[1]:.1%}.')
        print(f'Under {authority.__name__} labels, disputed-case scores: {disputed_scores[0]:.0%} and {disputed_scores[1]:.0%}.')


if __name__ == '__main__':
    main()
