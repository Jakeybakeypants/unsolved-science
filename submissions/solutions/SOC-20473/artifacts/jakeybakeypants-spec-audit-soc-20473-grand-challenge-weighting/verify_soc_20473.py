from fractions import Fraction


def rates(rows):
    agency_mean = sum(Fraction(tagged, total) for tagged, total in rows) / len(rows)
    program_share = Fraction(sum(tagged for tagged, total in rows), sum(total for tagged, total in rows))
    return agency_mean, program_share


def main():
    # Same two agencies and same program counts in both years.
    # Each pair is (programs classified as Grand Challenge programs, all programs).
    before = [(9, 10), (9, 90)]
    after = [(1, 10), (45, 90)]
    assert [total for tagged, total in before] == [total for tagged, total in after]
    start, end = rates(before), rates(after)
    changes = tuple(b - a for a, b in zip(start, end))
    assert changes == (Fraction(-1, 5), Fraction(7, 25))
    print('Synthetic complete census with identical agency sizes across years')
    for label, a, b, change in zip(('Equal-agency mean', 'Pooled program share'), start, end, changes):
        print(f'{label}: {float(a):.1%} to {float(b):.1%}; change {100 * float(change):+.1f} percentage points')
    small_delta, large_delta = (Fraction(b - a, n) for (a, n), (b, _) in zip(before, after))
    zero_weight = large_delta / (large_delta - small_delta)
    assert Fraction(1, 10) < zero_weight < Fraction(1, 2)
    print(f'Trend is zero at small-agency weight {zero_weight}; the two weighting rules lie on opposite sides')


if __name__ == '__main__':
    main()
