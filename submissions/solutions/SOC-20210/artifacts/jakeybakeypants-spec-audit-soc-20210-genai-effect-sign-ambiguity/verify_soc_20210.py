from collections import Counter
from fractions import Fraction


def make_world(treated_without_ai, untreated_with_ai):
    # Each row contains observed assignment and the two potential outcomes.
    return (
        [(1, treated_without_ai, 1)] * 75
        + [(1, treated_without_ai, 0)] * 25
        + [(0, 1, untreated_with_ai)] * 25
        + [(0, 0, untreated_with_ai)] * 75
    )


def observed_counts(rows):
    return Counter((assignment, with_ai if assignment else without_ai)
                   for assignment, without_ai, with_ai in rows)


def average_effect(rows):
    return Fraction(sum(with_ai - without_ai for _, without_ai, with_ai in rows),
                    len(rows))


def main():
    benefit = make_world(treated_without_ai=0, untreated_with_ai=1)
    harm = make_world(treated_without_ai=1, untreated_with_ai=0)
    observed = observed_counts(benefit)
    assert observed == observed_counts(harm)
    treated_rate = Fraction(observed[1, 1], observed[1, 0] + observed[1, 1])
    untreated_rate = Fraction(observed[0, 1], observed[0, 0] + observed[0, 1])
    gap = treated_rate - untreated_rate
    upper, lower = average_effect(benefit), average_effect(harm)
    assert (gap, lower, upper) == (Fraction(1, 2), Fraction(-1, 4), Fraction(3, 4))
    print(f'Identical observed counts in both worlds: {sorted(observed.items())}')
    print(f'Observed quality pass rates: AI {float(treated_rate):.0%}, no AI {float(untreated_rate):.0%}')
    print(f'Observed advantage in both worlds: {100 * gap:+.0f} percentage points')
    print(f'True average effect in the benefit world: {100 * upper:+.0f} percentage points')
    print(f'True average effect in the harm world: {100 * lower:+.0f} percentage points')
    print('An independent review of the same observed records cannot resolve the sign.')


if __name__ == '__main__':
    main()
