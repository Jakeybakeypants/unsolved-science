from fractions import Fraction
from math import comb


POPULATION = 100
RATE_DENOMINATOR = 1000
BACKGROUND_RATES = (10, 12, 14)
EXCESS_RATES = (50, 70, 90)


def mortality_pmf_numerators(background, plague, malaria):
    # Each individual has one categorical outcome: survival or a death by one cause.
    total = background + plague + malaria
    survival = RATE_DENOMINATOR - total
    return tuple(
        comb(POPULATION, deaths) * total ** deaths * survival ** (POPULATION - deaths)
        for deaths in range(POPULATION + 1)
    )


def main():
    plague_a = tuple(9 * excess // 10 for excess in EXCESS_RATES)
    malaria_a = tuple(excess - plague for excess, plague in zip(EXCESS_RATES, plague_a))
    plague_b, malaria_b = malaria_a, plague_a
    denominator = RATE_DENOMINATOR ** POPULATION

    # Independent period cohorts make equal marginal PMFs imply equal joint PMFs.
    for period, (background, pa, ma, pb, mb) in enumerate(
        zip(BACKGROUND_RATES, plague_a, malaria_a, plague_b, malaria_b), start=1
    ):
        pmf_a = mortality_pmf_numerators(background, pa, ma)
        pmf_b = mortality_pmf_numerators(background, pb, mb)
        assert sum(pmf_a) == sum(pmf_b) == denominator
        tv = Fraction(sum(abs(a - b) for a, b in zip(pmf_a, pmf_b)), 2 * denominator)
        assert tv == 0
        print(f'Period {period}: all-cause mortality {(background + pa + ma) / 10:.1f}%, exact total variation {tv}')

    share_a = Fraction(sum(plague_a), sum(EXCESS_RATES))
    share_b = Fraction(sum(plague_b), sum(EXCESS_RATES))
    assert share_a - share_b == Fraction(4, 5)
    expected_a = Fraction(POPULATION * sum(plague_a), RATE_DENOMINATOR)
    expected_b = Fraction(POPULATION * sum(plague_b), RATE_DENOMINATOR)
    print('Joint all-cause death-count distribution: exact total variation 0')
    print(f'Plague share of excess deaths: {float(share_a):.0%} versus {float(share_b):.0%}')
    print(f'Expected plague deaths across the three cohorts: {float(expected_a):.1f} versus {float(expected_b):.1f}')
    print('Maximum attribution accuracy with equal model priors and these observables: 50%')


if __name__ == '__main__':
    main()
