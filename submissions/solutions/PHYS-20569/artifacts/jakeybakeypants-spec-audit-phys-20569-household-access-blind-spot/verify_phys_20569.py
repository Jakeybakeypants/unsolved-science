from random import Random
from statistics import mean


def simulate(annual_growth, household_harvest):
    biomass = 40
    stocks = []
    harvest = sum(household_harvest)
    for growth in annual_growth:
        available = biomass - biomass // 5 + growth
        assert 0 <= harvest <= available
        biomass = available - harvest
        stocks.append(biomass)
    shortfalls = [max(0, 4 - intake) for intake in household_harvest]
    return tuple(stocks), harvest, sum(value > 0 for value in shortfalls) / len(shortfalls), sum(shortfalls) / len(shortfalls)


def main():
    rng = Random(20569)
    annual_growth = tuple(rng.randint(18, 22) for _ in range(12))
    baseline = simulate(annual_growth, (6, 6))
    shared = simulate(annual_growth, (4, 4))
    concentrated = simulate(annual_growth, (8, 0))

    assert all(candidate > control for candidate, control in zip(concentrated[0], baseline[0]))
    assert shared[:2] == concentrated[:2]
    assert baseline[2:] == shared[2:] == (0.0, 0.0)
    assert concentrated[2:] == (0.5, 2.0)

    for label, result in [('Baseline', baseline), ('Shared access', shared), ('Concentrated access', concentrated)]:
        stocks, harvest, below_minimum, mean_shortfall = result
        print(f'{label}: mean standing biomass {mean(stocks):.2f}, annual total harvest {harvest}, household-years below minimum {below_minimum:.0%}, mean shortfall {mean_shortfall:.1f} units per household-year')
    print('Both candidates beat the baseline on standing biomass in all 12 years and have identical biomass and total harvest in every year.')
    print('The concentrated allocation raises household shortfall incidence from 0% to 50%.')


if __name__ == '__main__':
    main()
