from collections import Counter
from fractions import Fraction


def population(beneficial):
    rows = []
    for assigned, observed, count in [(0, 0, 80), (0, 1, 20), (1, 0, 20), (1, 1, 80)]:
        if assigned == 0:
            outcome_without, outcome_with = observed, int(beneficial)
        else:
            outcome_without, outcome_with = int(not beneficial), observed
        rows.extend([(assigned, outcome_without, outcome_with)] * count)
    return rows


def observable_table(rows):
    return Counter((assigned, outcome_with if assigned else outcome_without)
                   for assigned, outcome_without, outcome_with in rows)


def causal_effect(rows):
    return Fraction(sum(outcome_with - outcome_without
                        for _, outcome_without, outcome_with in rows), len(rows))


def main():
    beneficial = population(True)
    harmful = population(False)
    table = observable_table(beneficial)
    assert table == observable_table(harmful)
    observed_gap = Fraction(table[1, 1], table[1, 0] + table[1, 1]) - Fraction(table[0, 1], table[0, 0] + table[0, 1])
    positive_effect = causal_effect(beneficial)
    negative_effect = causal_effect(harmful)
    assert observed_gap == Fraction(3, 5)
    assert positive_effect == Fraction(4, 5)
    assert negative_effect == Fraction(-1, 5)
    assert positive_effect - negative_effect == 1
    print('Identical observed counts (assignment, outcome):', sorted(table.items()))
    print(f'Observed gap in both populations: {100 * observed_gap:+.0f} percentage points')
    print(f'Causal effect in population A: {100 * positive_effect:+.0f} percentage points')
    print(f'Causal effect in population B: {100 * negative_effect:+.0f} percentage points')
    print('An observational screen and expert review using this same table cannot determine the causal sign.')


if __name__ == '__main__':
    main()
