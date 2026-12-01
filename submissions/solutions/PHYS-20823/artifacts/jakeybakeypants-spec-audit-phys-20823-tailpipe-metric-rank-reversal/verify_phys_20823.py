def main():
    distance_km = 100
    baseline_fuel_l = 6.0
    combustion_kg_per_l = 2.31
    electric_kwh = 20.0
    baseline_co2 = baseline_fuel_l * combustion_kg_per_l
    electric_tailpipe_co2 = 0.0
    tailpipe_reduction = (baseline_co2 - electric_tailpipe_co2) / baseline_co2
    break_even = baseline_co2 / electric_kwh

    print(f'Both vehicles deliver the same {distance_km} vehicle-km with equal occupancy.')
    print(f'Tailpipe score: baseline {baseline_co2:.2f} kg CO2, electric {electric_tailpipe_co2:.2f} kg CO2, electric reduction {tailpipe_reduction:.0%}')
    print(f'Break-even marginal electricity intensity: {break_even:.3f} kg CO2 per delivered kWh')

    for grid_intensity in (0.300, 0.800):
        generation_co2 = electric_kwh * grid_intensity
        operational_change = (generation_co2 - baseline_co2) / baseline_co2
        print(f'Grid intensity {grid_intensity:.3f}: electric operational CO2 {generation_co2:.2f} kg, change versus baseline {operational_change:+.2%}, tailpipe reduction {tailpipe_reduction:.0%}')

    assert electric_tailpipe_co2 < baseline_co2
    assert electric_kwh * 0.300 < baseline_co2 < electric_kwh * 0.800


if __name__ == '__main__':
    main()
