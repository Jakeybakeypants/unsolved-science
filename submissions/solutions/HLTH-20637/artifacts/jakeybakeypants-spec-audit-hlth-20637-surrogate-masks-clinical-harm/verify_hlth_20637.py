from fractions import Fraction


def rate(events, total):
    return Fraction(events, total)


def main():
    total = 1000
    # Synthetic comparison in one hypothetical indication population.
    # Rows are favorable and unfavorable early hemodynamics.
    # Columns are alive and dead at one year. Early status is recorded for all.
    comparator = ((630, 70), (270, 30))
    tavi_benefit = ((855, 45), (95, 5))
    tavi_harm = ((720, 180), (80, 20))
    for table in (comparator, tavi_benefit, tavi_harm):
        assert sum(sum(row) for row in table) == total

    baseline_surrogate = rate(sum(comparator[0]), total)
    baseline_mortality = rate(sum(row[1] for row in comparator), total)
    print('Synthetic early hemodynamic endpoint and one-year all-cause mortality')
    print(f'Comparator: favorable {baseline_surrogate:.1%}, mortality {baseline_mortality:.1%}')
    effects = []
    for label, table in (('Benefit', tavi_benefit), ('Harm', tavi_harm)):
        surrogate = rate(sum(table[0]), total)
        mortality = rate(sum(row[1] for row in table), total)
        surrogate_gap = surrogate - baseline_surrogate
        mortality_gap = mortality - baseline_mortality
        assert surrogate_gap == Fraction(1, 5)
        effects.append(mortality_gap)
        print(f'{label}: favorable {surrogate:.1%}, gain {100 * float(surrogate_gap):+.1f} pp; mortality {mortality:.1%}, difference {100 * float(mortality_gap):+.1f} pp')

    assert effects == [Fraction(-1, 20), Fraction(1, 10)]
    spread = effects[1] - effects[0]
    print(f'Identical early endpoint counts in both arms allow a {100 * float(spread):.1f} pp difference in the mortality effect and opposite effect signs.')


if __name__ == '__main__':
    main()
