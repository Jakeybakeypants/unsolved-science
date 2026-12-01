from fractions import Fraction


def observed_table(units):
    return tuple(
        sum(a == adoption and (y1 if a else y0) == outcome for a, y0, y1 in units)
        for adoption in (0, 1)
        for outcome in (0, 1)
    )


def average_effect(units):
    return Fraction(sum(y1 - y0 for _, y0, y1 in units), len(units))


def main():
    # Each record contains adoption, outcome without adoption, and outcome with adoption.
    observed = [(0, 0)] * 3 + [(0, 1)] + [(1, 0)] + [(1, 1)] * 3
    favorable = [(a, 0, y) if a else (a, y, 1) for a, y in observed]
    unfavorable = [(a, 1, y) if a else (a, y, 0) for a, y in observed]

    table = observed_table(favorable)
    assert table == observed_table(unfavorable) == (3, 1, 1, 3)
    control_rate = Fraction(table[1], sum(table[:2]))
    adoption_rate = Fraction(table[3], sum(table[2:]))
    observed_gap = adoption_rate - control_rate
    lower = average_effect(unfavorable)
    upper = average_effect(favorable)
    assert (observed_gap, lower, upper) == (Fraction(1, 2), Fraction(-1, 4), Fraction(3, 4))

    print(f'Identical observed counts (control failure, control success, adoption failure, adoption success): {table}')
    print(f'Observed success: control {control_rate:.0%}, adoption {adoption_rate:.0%}, gap {100 * observed_gap:+.0f} percentage points')
    print(f'Compatible causal effects: {100 * lower:+.0f} and {100 * upper:+.0f} percentage points')
    print('The observed table leaves the direction of the causal effect unidentified.')


if __name__ == '__main__':
    main()
