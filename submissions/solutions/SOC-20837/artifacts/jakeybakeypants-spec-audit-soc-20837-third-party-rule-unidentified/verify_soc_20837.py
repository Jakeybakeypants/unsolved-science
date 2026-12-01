from fractions import Fraction


def grant(challenger, severity, extend_strict_review):
    threshold = 80 if challenger == 'signatory' or extend_strict_review else 40
    return severity > threshold


def grant_rate(predictions):
    return Fraction(sum(predictions), len(predictions))


def main():
    # Synthetic decision table. Score cutoffs model two different standards.
    observed = [('signatory', score) for score in range(1, 101)]
    observed += [('third_party', score) for score in range(1, 41)]
    observed += [('third_party', score) for score in range(81, 101)]
    labels = [score > 80 for _, score in observed]
    strict = [grant(challenger, score, True) for challenger, score in observed]
    limited = [grant(challenger, score, False) for challenger, score in observed]
    assert len(observed) == 160
    assert strict == limited == labels
    party_rate = grant_rate(strict[:100])
    third_party_rate = grant_rate(strict[100:])
    assert (party_rate, third_party_rate) == (Fraction(1, 5), Fraction(1, 3))

    full_scores = range(1, 101)
    strict_rate = grant_rate([grant('third_party', score, True) for score in full_scores])
    limited_rate = grant_rate([grant('third_party', score, False) for score in full_scores])
    disagreements = sum(grant('third_party', score, True) != grant('third_party', score, False) for score in full_scores)
    assert (strict_rate, limited_rate, disagreements) == (Fraction(1, 5), Fraction(3, 5), 40)
    assert all(not grant('third_party', score, True) and grant('third_party', score, False) for score in range(41, 81))

    print('Synthetic analytical screen: both rules match all 160 observed decisions.')
    print(f'Observed grant rates under either rule: signatory {party_rate}, third party {third_party_rate}.')
    print(f'Uniform third-party test: strict extension {float(strict_rate):.0%}, signatory-only strict review {float(limited_rate):.0%}.')
    print(f'Rules disagree on {disagreements}/100 third-party profiles and all 40 excluded profiles.')


if __name__ == '__main__':
    main()
