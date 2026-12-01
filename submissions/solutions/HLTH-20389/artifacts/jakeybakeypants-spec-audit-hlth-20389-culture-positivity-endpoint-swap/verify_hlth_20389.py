from fractions import Fraction

N = 1000


def rates(asymptomatic_positive, symptomatic_confirmed):
    culture_negative = N - asymptomatic_positive - symptomatic_confirmed
    assert min(culture_negative, asymptomatic_positive, symptomatic_confirmed) >= 0
    return (
        Fraction(asymptomatic_positive + symptomatic_confirmed, N),
        Fraction(symptomatic_confirmed, N),
    )


def pct(rate):
    return f'{float(rate):.1%}'


def main():
    # Disjoint patient categories over the same follow-up window with complete ascertainment.
    baseline = rates(280, 20)
    harmful_candidate = rates(110, 40)
    beneficial_candidate = rates(140, 10)

    for name, (culture_positive, symptomatic_uti) in (
        ('Baseline', baseline),
        ('Candidate A', harmful_candidate),
        ('Candidate B', beneficial_candidate),
    ):
        print(f'{name}: any positive culture = {pct(culture_positive)}; symptomatic UTI = {pct(symptomatic_uti)}')

    assert harmful_candidate[0] == beneficial_candidate[0] == baseline[0] / 2
    assert harmful_candidate[1] == 2 * baseline[1]
    assert beneficial_candidate[1] == baseline[1] / 2

    print('Both candidates beat baseline by 50% on the culture-positivity score.')
    print('Symptomatic UTI rises by 2 percentage points for A and falls by 1 point for B.')
    print('The same submitted score is compatible with opposite clinical effects.')
    print('This tests a metric permitted by the written criteria, not an implemented verifier.')


if __name__ == '__main__':
    main()
