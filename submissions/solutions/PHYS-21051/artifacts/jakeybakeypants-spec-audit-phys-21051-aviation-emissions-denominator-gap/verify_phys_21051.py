from fractions import Fraction


def main():
    # Illustrative fleet data with a fixed route, load, and fuel-to-CO2 factor.
    passengers_per_flight = 150
    distance_km = 1000
    co2_per_kg_fuel = Fraction(79, 25)
    baseline_fuel_kg = 5000
    candidate_fuel_kg = 4000
    baseline_flights = 100
    passenger_km = passengers_per_flight * distance_km

    baseline_intensity = baseline_fuel_kg * co2_per_kg_fuel / passenger_km
    candidate_intensity = candidate_fuel_kg * co2_per_kg_fuel / passenger_km
    intensity_change_pct = 100 * (candidate_intensity / baseline_intensity - 1)
    baseline_co2_kg = baseline_fuel_kg * co2_per_kg_fuel * baseline_flights
    break_even_flights = baseline_co2_kg / (candidate_fuel_kg * co2_per_kg_fuel)

    assert intensity_change_pct == -20
    assert break_even_flights == 125
    print(f'Exact baseline intensity: {baseline_intensity} kg CO2 per passenger-km')
    print(f'Exact candidate intensity: {candidate_intensity} kg CO2 per passenger-km')
    print(f'Exact intensity change in both scenarios: {intensity_change_pct}%')
    print(f'Baseline fleet CO2: {baseline_co2_kg} kg over the reporting period')
    print(f'Exact break-even traffic: {break_even_flights} candidate flights')

    for candidate_flights, expected_change_pct in [(100, -20), (150, 20)]:
        candidate_co2_kg = candidate_fuel_kg * co2_per_kg_fuel * candidate_flights
        fleet_change_pct = 100 * (candidate_co2_kg / baseline_co2_kg - 1)
        assert fleet_change_pct == expected_change_pct
        intensity_reduced = candidate_intensity < baseline_intensity
        fleet_co2_reduced = candidate_co2_kg < baseline_co2_kg
        assert intensity_reduced
        assert fleet_co2_reduced == (candidate_flights < break_even_flights)
        print(f'{candidate_flights} candidate flights: {candidate_co2_kg} kg fleet CO2, change {fleet_change_pct}%, intensity reduction {intensity_reduced}, fleet CO2 reduction {fleet_co2_reduced}')


if __name__ == '__main__':
    main()
