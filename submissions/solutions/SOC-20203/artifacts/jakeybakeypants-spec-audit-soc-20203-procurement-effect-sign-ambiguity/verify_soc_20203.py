from fractions import Fraction


def observed_outcomes(world):
    return tuple((award, (y0, y1)[award]) for award, y0, y1 in world)


def average_effect(world):
    return Fraction(sum(y1 - y0 for _, y0, y1 in world), len(world))


def observed_rate(records, group):
    outcomes = [outcome for award, outcome in records if award == group]
    return Fraction(sum(outcomes), len(outcomes))


def main():
    # Each row is one unit: award status and observed innovation outcome.
    records = ((1, 1),) * 3 + ((1, 0),) + ((0, 1),) + ((0, 0),) * 3
    # Complete the missing binary potential outcomes at both extremes.
    lower = tuple((award, 1 if award else y, y if award else 0) for award, y in records)
    upper = tuple((award, 0 if award else y, y if award else 1) for award, y in records)
    assert observed_outcomes(lower) == observed_outcomes(upper) == records
    awarded = observed_rate(records, 1)
    unawarded = observed_rate(records, 0)
    gap = awarded - unawarded
    lower_effect = average_effect(lower)
    upper_effect = average_effect(upper)
    assert (awarded, unawarded, gap) == (Fraction(3, 4), Fraction(1, 4), Fraction(1, 2))
    assert (lower_effect, upper_effect) == (Fraction(-1, 4), Fraction(3, 4))
    print(f'Identical observed records in both worlds: {records}')
    print(f'Innovation rates: awarded={awarded}, unawarded={unawarded}, difference={gap}')
    print(f'Compatible average causal effects: {lower_effect} and {upper_effect}')
    print('PASS: the exact observed difference leaves the causal sign unidentified.')


if __name__ == '__main__':
    main()
