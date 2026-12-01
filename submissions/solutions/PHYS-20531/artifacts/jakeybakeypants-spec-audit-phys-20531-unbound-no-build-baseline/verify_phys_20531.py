from fractions import Fraction


def main():
    years = 30
    shared_years = 5
    trips_per_year = 10_000_000
    construction_tonnes = 600_000
    build_annual_tonnes = 20_000
    early_no_build_tonnes = 50_000
    later_years = years - shared_years
    build_total = construction_tonnes + years * build_annual_tonnes
    baselines = {
        'constant-intensity no-build': (early_no_build_tonnes,) * years,
        'lower-intensity no-build': (early_no_build_tonnes,) * shared_years
        + (20_000,) * later_years,
    }
    paths = tuple(baselines.values())
    assert all(len(path) == years for path in paths)
    assert paths[0][:shared_years] == paths[1][:shared_years]
    print('Synthetic exact comparison, not a live verifier test')
    print(f'Fixed demand: {trips_per_year:,} trips per year for {years} years')
    print(f'Fixed build: {build_total:,} t CO2e including construction')
    print(f'Both no-build paths: {early_no_build_tonnes:,} t CO2e/year for the first {shared_years} years')
    deltas = []
    for label, path in baselines.items():
        baseline_total = sum(path)
        delta = build_total - baseline_total
        deltas.append(delta)
        print(f'{label}: {baseline_total:,} t CO2e; build minus no-build {delta:+,} t CO2e; build reduces emissions: {delta < 0}')
    assert deltas == [-300_000, 450_000]
    crossover = Fraction(build_total - shared_years * early_no_build_tonnes, later_years)
    kg_per_trip = crossover * 1000 / trips_per_year
    assert paths[1][-1] < crossover < paths[0][-1]
    assert kg_per_trip == Fraction(19, 5)
    print(f'Exact break-even in years 6 through 30: {crossover} t CO2e/year ({kg_per_trip} kg CO2e/trip)')
    print('Result: choosing the unbound no-build trajectory reverses the sign without changing the build or rounding any value.')


if __name__ == '__main__':
    main()
