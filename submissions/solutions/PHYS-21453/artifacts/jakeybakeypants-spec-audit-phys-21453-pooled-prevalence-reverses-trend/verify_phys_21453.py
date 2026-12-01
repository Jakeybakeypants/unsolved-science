from fractions import Fraction

# Each pair gives the number of paintings with a specified ground and the total.
# The same two production centers appear in the same order in both periods.
corpora = {
    'within-center increase': (((79, 90), (1, 10)), ((9, 10), (11, 90))),
    'within-center decrease': (((72, 90), (8, 10)), ((2, 10), (18, 90))),
}


def pooled_counts(period):
    return tuple(sum(counts) for counts in zip(*period))


def center_rates(period):
    return tuple(Fraction(positive, total) for positive, total in period)


def percentage_points(change):
    return f'{float(100 * change):+.2f} pp'


def main():
    standardized_changes = {}
    for name, (early, late) in corpora.items():
        assert pooled_counts(early) == (80, 100)
        assert pooled_counts(late) == (20, 100)
        assert tuple(total for _, total in early) == (90, 10)
        assert tuple(total for _, total in late) == (10, 90)
        pooled_change = Fraction(*pooled_counts(late)) - Fraction(*pooled_counts(early))
        center_changes = tuple(after - before for before, after in zip(center_rates(early), center_rates(late)))
        standardized_change = sum(center_changes) / len(center_changes)
        standardized_changes[name] = standardized_change
        print(name)
        print(f'  Pooled prevalence: 80% to 20% ({percentage_points(pooled_change)})')
        print(f'  Center A: {percentage_points(center_changes[0])}')
        print(f'  Center B: {percentage_points(center_changes[1])}')
        print(f'  Equal-weight center-standardized change: {percentage_points(standardized_change)}')

    assert standardized_changes['within-center increase'] == Fraction(1, 45)
    assert standardized_changes['within-center decrease'] == Fraction(-3, 5)
    print('Identical period totals and center sample sizes permit opposite standardized trends, even with perfect ground classification.')


if __name__ == '__main__':
    main()
