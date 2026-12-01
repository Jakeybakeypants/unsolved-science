from itertools import product


def dependence_proxy(dependent, timely_offset):
    return int(dependent)


def compensation_sensitive(dependent, timely_offset):
    return int(dependent and not timely_offset)


def correct(rule, rows):
    return sum(rule(dependent, offset) == label for dependent, offset, label in rows)


def main():
    # Synthetic case cards, not observations or output from the pending verifier.
    # Label: controlling enterprise owes damages under German AktG section 317.
    # For dependent cards, stipulate qualifying induced harm, no control agreement,
    # and no prudent-manager defense. Offset means full actual compensation by
    # fiscal year-end. No card has a separate legal claim to a compensating benefit.
    # Nondependent cards have no qualifying controlling enterprise under section 317.
    screening = [(False, False, 0), (True, False, 1)]
    # Independent truth table for matched dependent cases: only offset changes.
    challenge = [(True, False, 1), (True, True, 0)]
    # Enumerate every binary dependence-only rule, not just the identity proxy.
    best_control_only = max(
        sum(outputs[int(dep)] == label for dep, offset, label in challenge)
        for outputs in product((0, 1), repeat=2)
    )
    assert [label for dep, offset, label in screening] == [0, 1]
    assert correct(dependence_proxy, screening) == correct(compensation_sensitive, screening) == 2
    assert correct(dependence_proxy, challenge) == best_control_only == 1
    assert correct(compensation_sensitive, challenge) == 2
    for name, rule in [('Dependence proxy', dependence_proxy), ('Compensation-sensitive rule', compensation_sensitive)]:
        print(f'{name}: screening {correct(rule, screening)}/2; matched challenge {correct(rule, challenge)}/2')
    compensated = challenge[1:]
    print(f'Timely compensated dependent cases: proxy false positives {1 - correct(dependence_proxy, compensated)}/1; compensation-sensitive false positives {1 - correct(compensation_sensitive, compensated)}/1')
    print(f'Best possible accuracy using dependence alone on the matched pair: {best_control_only}/2 = {best_control_only / 2:.0%}')


if __name__ == '__main__':
    main()
