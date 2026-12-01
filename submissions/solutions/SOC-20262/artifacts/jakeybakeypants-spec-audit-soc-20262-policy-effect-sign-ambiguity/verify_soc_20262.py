from fractions import Fraction


def observed_rows(units):
    return [(adopted, y1 if adopted else y0) for adopted, y0, y1 in units]


def average_effect(units):
    return Fraction(sum(y1 - y0 for adopted, y0, y1 in units), len(units))


def main():
    # Synthetic university data. Adoption and outcome are binary.
    observed = [(1, 1)] * 6 + [(1, 0)] * 2 + [(0, 1)] * 2 + [(0, 0)] * 6
    # These assignments attain the upper and lower effect bounds.
    upper = [(a, 0, y) if a else (a, y, 1) for a, y in observed]
    lower = [(a, 1, y) if a else (a, y, 0) for a, y in observed]
    assert observed_rows(upper) == observed_rows(lower) == observed
    adopter_rate = Fraction(sum(y for a, y in observed if a), 8)
    nonadopter_rate = Fraction(sum(y for a, y in observed if not a), 8)
    gap = adopter_rate - nonadopter_rate
    low, high = average_effect(lower), average_effect(upper)
    assert (gap, low, high) == (Fraction(1, 2), Fraction(-1, 4), Fraction(3, 4))
    print(f'Identical observed rows in both worlds: {len(observed)}')
    print(f'Success rates for adopters and nonadopters: {adopter_rate}, {nonadopter_rate}')
    print(f'Observed risk difference in both worlds: {gap}')
    print(f'Sharp finite-sample average causal effect bounds: [{low}, {high}]')
    print('The same reproducible screen is compatible with opposite causal signs.')


if __name__ == '__main__':
    main()
