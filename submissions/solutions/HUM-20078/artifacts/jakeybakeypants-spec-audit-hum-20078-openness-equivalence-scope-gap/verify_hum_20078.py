from fractions import Fraction


def agreement_rate(cases):
    return Fraction(sum(descriptive == normative for descriptive, normative in cases), len(cases))


def necessarily_equivalent(worlds):
    return all(descriptive == normative for descriptive, normative in worlds)


def main():
    # Each pair records the truth values of a descriptive and a normative claim.
    actual = (True, True)
    # These are hypotheses consistent with the reasoner's stipulated evidence.
    evidence_cases = ((False, False), (False, True), (True, False), actual)
    answers_given_description = {normative for descriptive, normative in evidence_cases if descriptive}
    assert answers_given_description == {False, True}
    screen_score = agreement_rate(evidence_cases)
    assert screen_score == Fraction(1, 2)
    models = {
        'equivalence': ((False, False), actual),
        'non-equivalence': evidence_cases,
    }
    results = {}
    for name, worlds in models.items():
        assert actual in worlds
        assert set(worlds).issubset(evidence_cases)
        results[name] = necessarily_equivalent(worlds)
        print(f'{name}: {len(answers_given_description)} answers given the description, '
              f'evidence-case agreement {screen_score}, '
              f'metaphysical-world agreement {agreement_rate(worlds)}, '
              f'necessary equivalence {results[name]}')
    assert results == {'equivalence': True, 'non-equivalence': False}
    print('Same actual valuation and identical evidence cases yield opposite answers about necessary equivalence.')


if __name__ == '__main__':
    main()
