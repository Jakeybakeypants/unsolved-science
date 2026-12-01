def main():
    # All quantities are integer carbon units over the same interval.
    gross_land_uptake = 12
    downstream_export = 4
    observed = (2, 0)

    def stock_changes(land_respiration, lateral_transfer, aquatic_outgassing):
        return (
            gross_land_uptake - land_respiration - lateral_transfer,
            lateral_transfer - aquatic_outgassing - downstream_export,
        )

    # Positive aquatic outgassing means carbon moves into the atmosphere.
    # Enumerate nonnegative land respiration and land-to-water transfer.
    feasible = []
    for transfer in range(gross_land_uptake - observed[0] + 1):
        respiration = gross_land_uptake - observed[0] - transfer
        outgassing = transfer - downstream_export - observed[1]
        assert stock_changes(respiration, transfer, outgassing) == observed
        feasible.append((respiration, transfer, outgassing))

    first, second = feasible[1], feasible[7]
    assert first == (9, 1, -3)
    assert second == (3, 7, 3)
    print(f'Common observations: land stock change={observed[0]}, aquatic stock change={observed[1]}, gross land uptake={gross_land_uptake}, downstream export={downstream_export}')
    for respiration, transfer, outgassing in (first, second):
        print(f'Land respiration={respiration}, lateral transfer={transfer}, aquatic outgassing={outgassing}, exact balance residuals=(0, 0)')
    possible = sorted({row[2] for row in feasible})
    assert possible == list(range(-4, 7))
    print(f'{len(possible)} feasible integer outgassing values from {possible[0]} to {possible[-1]}, including both signs')
    print(f'An independent lateral transfer measurement of {second[1]} fixes aquatic outgassing at {second[1] - downstream_export - observed[1]}')


if __name__ == '__main__':
    main()
