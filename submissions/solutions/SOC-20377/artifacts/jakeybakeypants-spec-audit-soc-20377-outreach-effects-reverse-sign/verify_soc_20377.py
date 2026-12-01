from fractions import Fraction
from itertools import product


def effects(missing_control, missing_outreach):
    # Each row contains a count, outreach exposure, and observed quiz outcome.
    groups = [(160, 1, 1), (40, 1, 0), (40, 0, 1), (160, 0, 0)]
    observed = []
    total_effect = 0
    for count, exposure, outcome in groups:
        without = missing_control if exposure else outcome
        with_outreach = outcome if exposure else missing_outreach
        observed.append((count, exposure, (without, with_outreach)[exposure]))
        total_effect += count * (with_outreach - without)
    return observed, Fraction(total_effect, sum(row[0] for row in groups))


def main():
    observed, lower = effects(1, 0)
    observed_again, upper = effects(0, 1)
    assert observed == observed_again
    rates = [Fraction(sum(n * y for n, a, y in observed if a == arm),
                      sum(n for n, a, y in observed if a == arm))
             for arm in (0, 1)]
    naive = rates[1] - rates[0]
    # The total effect is linear in the missing binary outcomes. Assigning
    # every missing value in each arm to 0 or 1 attains the sharp extremes.
    corners = [effects(*assignment)[1] for assignment in product((0, 1), repeat=2)]
    assert (min(corners), max(corners)) == (lower, upper)
    assert (naive, lower, upper) == (Fraction(3, 5), Fraction(-1, 5), Fraction(4, 5))
    print(f'Identical records for 400 participants: outreach {rates[1]:.0%}, comparison {rates[0]:.0%}')
    print(f'Observed difference: {100 * naive:+.0f} percentage points')
    print(f'Sharp bounds on the average causal effect: {100 * lower:+.0f} to {100 * upper:+.0f} percentage points')
    print('The same observed records admit both a harmful and a beneficial outreach effect.')


if __name__ == '__main__':
    main()
