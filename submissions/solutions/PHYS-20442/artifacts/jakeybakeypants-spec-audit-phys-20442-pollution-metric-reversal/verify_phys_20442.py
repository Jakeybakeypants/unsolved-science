from fractions import Fraction


def measure(food_kg, outlet_records):
    # Each record gives daily discharge in cubic meters and a constant concentration in mg/L.
    # One mg/L multiplied by one cubic meter gives one gram.
    water_m3 = sum(volume for volume, _ in outlet_records)
    export_g = sum(volume * concentration for volume, concentration in outlet_records)
    daily_mean_mg_l = Fraction(sum(concentration for _, concentration in outlet_records), len(outlet_records))
    return food_kg, water_m3, daily_mean_mg_l, export_g, Fraction(export_g, water_m3), Fraction(export_g, food_kg)


def percent_change(before, after):
    return 100 * (Fraction(after) / Fraction(before) - 1)


def main():
    baseline = measure(100, [(100, 8), (300, 4)])
    candidate = measure(120, [(100, 1), (300, 7)])
    expected_baseline = (100, 400, 6, 2000, 5, 20)
    expected_candidate = (120, 400, 4, 2200, Fraction(11, 2), Fraction(55, 3))
    assert baseline == expected_baseline
    assert candidate == expected_candidate

    more_food = candidate[0] > baseline[0]
    lower_daily_mean = candidate[2] < baseline[2]
    lower_absolute_export = candidate[3] < baseline[3]
    lower_export_per_kg = candidate[5] < baseline[5]
    assert more_food and lower_daily_mean and lower_export_per_kg
    assert candidate[3] > baseline[3] and candidate[4] > baseline[4]

    rows = (
        ('Harvested food (kg)', 0),
        ('Total outlet discharge (m3)', 1),
        ('Arithmetic mean of daily concentrations (mg/L)', 2),
        ('Total pollutant export (g)', 3),
        ('Flow-weighted concentration (mg/L)', 4),
        ('Pollutant export per kg of food (g/kg)', 5),
    )
    for label, index in rows:
        before, after = baseline[index], candidate[index]
        print(f'{label}: {before} -> {after} ({percent_change(before, after)}%)')

    print('Exact pass under daily mean criterion:', more_food and lower_daily_mean)
    print('Exact pass under export per kg criterion:', more_food and lower_export_per_kg)
    print('Exact pass under absolute export criterion:', more_food and lower_absolute_export)


if __name__ == '__main__':
    main()
