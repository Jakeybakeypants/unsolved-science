def totals(years):
    # kg CO2e per square metre of equivalent usable housing
    renovation = 300 + 30 * years
    demolition_rebuild = 1000 + 10 * years
    return renovation, demolition_rebuild


def main():
    # Same floor area, occupancy, and service level in both options.
    # Both options can serve for 60 years without major replacement.
    # Count upfront and operating emissions through the study cutoff.
    # The rebuild upfront total includes demolition of the old building.
    for years in (30, 35, 60):
        renovation, rebuild = totals(years)
        delta = renovation - rebuild
        winner = 'renovation' if delta < 0 else 'demolition and rebuild' if delta > 0 else 'tie'
        print(f'{years} years: renovation={renovation}, rebuild={rebuild}, renovation minus rebuild={delta} kg CO2e/m2; lower emissions: {winner}')
    assert totals(30) == (1200, 1300)
    assert totals(35) == (1350, 1350)
    assert totals(60) == (2100, 1600)
    print('Only the common study horizon changes. The exact break-even horizon is 35 years.')


if __name__ == '__main__':
    main()
