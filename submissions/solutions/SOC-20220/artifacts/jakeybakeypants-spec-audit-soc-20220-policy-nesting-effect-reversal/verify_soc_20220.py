from collections import Counter
from fractions import Fraction


def build_population(treated_counterfactual, comparison_counterfactual):
    treated = [(1, treated_counterfactual, int(i < 60)) for i in range(100)]
    comparison = [(0, int(i < 40), comparison_counterfactual) for i in range(100)]
    return treated + comparison


def observed_counts(population):
    return Counter((assignment, y1 if assignment else y0) for assignment, y0, y1 in population)


def average_effect(population):
    return Fraction(sum(y1 - y0 for _, y0, y1 in population), len(population))


def main():
    beneficial = build_population(0, 1)
    harmful = build_population(1, 0)
    counts = observed_counts(beneficial)
    assert counts == observed_counts(harmful)
    treated_rate = Fraction(counts[1, 1], counts[1, 0] + counts[1, 1])
    comparison_rate = Fraction(counts[0, 1], counts[0, 0] + counts[0, 1])
    observed_gap = treated_rate - comparison_rate
    upper = average_effect(beneficial)
    lower = average_effect(harmful)
    assert (observed_gap, lower, upper) == (Fraction(1, 5), Fraction(-2, 5), Fraction(3, 5))
    print(f'Shared observed counts (assignment, outcome): {sorted(counts.items())}')
    print(f'Observed success rates: nested={treated_rate:.0%}, comparison={comparison_rate:.0%}')
    print(f'Reproduced observed gap: {100 * observed_gap:+.0f} percentage points')
    print(f'Compatible average causal effects: {100 * lower:+.0f} and {100 * upper:+.0f} percentage points')
    print('These attain the sharp bounds because every unobserved binary potential outcome is set to the endpoint that minimizes or maximizes the effect.')


if __name__ == '__main__':
    main()
