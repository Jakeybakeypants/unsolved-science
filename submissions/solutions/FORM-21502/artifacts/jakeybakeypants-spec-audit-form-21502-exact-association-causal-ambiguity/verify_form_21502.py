from collections import Counter
from fractions import Fraction


def observed_table(teams):
    return Counter((ground, outcomes[ground]) for ground, outcomes in teams)


def average_effect(teams):
    return Fraction(sum(y1 - y0 for _, (y0, y1) in teams), len(teams))


def main():
    # Each row records a synthetic team's common-ground condition and observed outcome.
    observed = [(0, 0)] * 8 + [(0, 1)] * 2 + [(1, 0)] * 2 + [(1, 1)] * 8

    # Complete the unobserved potential outcome to minimize or maximize the effect.
    lower_world = [(ground, (outcome, 0) if ground == 0 else (1, outcome))
                   for ground, outcome in observed]
    upper_world = [(ground, (outcome, 1) if ground == 0 else (0, outcome))
                   for ground, outcome in observed]
    for world in (lower_world, upper_world):
        assert [(ground, outcomes[ground]) for ground, outcomes in world] == observed

    table = observed_table(lower_world)
    assert table == observed_table(upper_world) == Counter(observed)
    low_rate = Fraction(table[0, 1], table[0, 0] + table[0, 1])
    high_rate = Fraction(table[1, 1], table[1, 0] + table[1, 1])
    association = high_rate - low_rate
    lower = average_effect(lower_world)
    upper = average_effect(upper_world)
    assert (association, lower, upper) == (Fraction(3, 5), Fraction(-1, 5), Fraction(4, 5))
    print('Shared observed counts by (common ground, integration success):', sorted(table.items()))
    print(f'Exact observed success rates: low={low_rate}, high={high_rate}, gap={association}')
    print(f'Same observed records, opposite average intervention effects: {lower} and {upper}')
    print(f'Sharp effect bounds given only these records and binary potential outcomes: [{lower}, {upper}]')


if __name__ == '__main__':
    main()
