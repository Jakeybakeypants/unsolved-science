from fractions import Fraction
from itertools import product


def main():
    # Keys encode openness, problem solving, and blaming in that order.
    # Values count assigned participants, observed outcomes, and observed successes.
    observed = {
        (openness, solving, blaming): (100, 50, 20 + 10 * openness)
        for openness, solving, blaming in product((0, 1), repeat=3)
    }

    def risk_difference(missing_successes=None):
        totals = [[0, 0], [0, 0]]
        for cell, (assigned, measured, successes) in observed.items():
            openness = cell[0]
            if missing_successes is None:
                denominator = measured
                added = 0
            else:
                denominator = assigned
                added = missing_successes[cell]
                assert 0 <= added <= assigned - measured
            totals[openness][0] += successes + added
            totals[openness][1] += denominator
        return Fraction(*totals[1]) - Fraction(*totals[0])

    upper_world = {
        cell: (assigned - measured) * cell[0]
        for cell, (assigned, measured, _) in observed.items()
    }
    lower_world = {
        cell: (assigned - measured) * (1 - cell[0])
        for cell, (assigned, measured, _) in observed.items()
    }
    observed_rd = risk_difference()
    lower = risk_difference(lower_world)
    upper = risk_difference(upper_world)
    separation = upper - lower
    assert (observed_rd, lower, upper, separation) == (
        Fraction(1, 5), Fraction(-2, 5), Fraction(3, 5), Fraction(1)
    )
    print('Identical observed records in both worlds: 8 cells, 800 assigned, 400 measured.')
    print(f'Complete-case openness risk difference: {100 * float(observed_rd):+.1f} percentage points')
    print(f'Sharp full-cohort contrast bounds: [{100 * float(lower):+.1f}, {100 * float(upper):+.1f}] percentage points')
    print(f'Observationally indistinguishable completions differ by {100 * float(separation):.1f} percentage points.')


if __name__ == '__main__':
    main()
