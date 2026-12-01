from itertools import product


def main():
    cases = tuple(product((0, 1), repeat=2))
    observed = tuple(case for case in cases if case[0] == case[1])

    # Each case records the truth values of a candidate natural predicate and 'good'.
    # The identity model admits only matching values. The open model admits all four cases.
    admissible = {'identity': set(observed), 'open': set(cases)}
    disagreement_counts = {}
    for name, allowed in admissible.items():
        fit = sum(case in allowed for case in observed)
        answers = {good for natural, good in allowed if natural == 1}
        disagreements = sum(natural != good for natural, good in allowed)
        disagreement_counts[name] = disagreements
        print(f'{name}: observed fit {fit}/{len(observed)}, '
              f'admissible disagreements {disagreements}/{len(allowed)}, '
              f'possible answers given natural predicate true: {sorted(answers)}')
        assert fit == len(observed)
        assert answers == ({1} if name == 'identity' else {0, 1})

    assert disagreement_counts == {'identity': 0, 'open': 2}
    print('Perfect observed agreement leaves the modeled entailment unidentified.')


if __name__ == '__main__':
    main()
