from itertools import product


def accuracy(rule, cases):
    return sum(rule(history, state_basis) == outcome
               for history, state_basis, outcome in cases) / len(cases)


def main():
    # Synthetic legal screening fixture. Each row is a distinct case profile.
    # The flags encode historical support and support inferred from Virginia's
    # constitutional text or structure. The outcome is recognition of the right.
    profiles = [(index, support, support, support)
                for index in range(100) for support in (0, 1)]
    training = [(history, state_basis, outcome)
                for index, history, state_basis, outcome in profiles if index < 60]
    holdout = [(history, state_basis, outcome)
               for index, history, state_basis, outcome in profiles if index >= 60]
    rules = {
        'historical support': lambda h, s: h,
        'Virginia constitutional support': lambda h, s: s,
        'both forms of support': lambda h, s: h & s,
        'either form of support': lambda h, s: h | s,
    }
    assert len(training) == 120 and len(holdout) == 80
    for name, rule in rules.items():
        train_score = accuracy(rule, training)
        holdout_score = accuracy(rule, holdout)
        assert train_score == holdout_score == 1.0
        print(f'{name}: {train_score:.0%} training, {holdout_score:.0%} holdout')

    all_inputs = list(product((0, 1), repeat=2))
    observed = {(h, s) for h, s, _ in training + holdout}
    conflict_inputs = [pair for pair in all_inputs if pair not in observed]
    history_rule = rules['historical support']
    state_rule = rules['Virginia constitutional support']
    disagreements = sum(history_rule(*pair) != state_rule(*pair)
                        for pair in conflict_inputs)
    compatible_maps = {tuple(rule(*pair) for pair in conflict_inputs)
                       for rule in rules.values()}
    assert len(observed) == 2 and disagreements == len(conflict_inputs) == 2
    assert compatible_maps == set(product((0, 1), repeat=2))
    print(f'Coverage: {len(observed)}/{len(all_inputs)} support combinations')
    for history, state_basis in conflict_inputs:
        print(f'history={history}, Virginia basis={state_basis}: '
              f'history rule={history_rule(history, state_basis)}, '
              f'Virginia rule={state_rule(history, state_basis)}')
    print(f'Disagreement on omitted combinations: {disagreements}/{len(conflict_inputs)}')
    print(f'Compatible outcome maps on omitted combinations: {len(compatible_maps)}/4')


if __name__ == '__main__':
    main()
