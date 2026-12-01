from fractions import Fraction


def measure(legs):
    tonne_km = sum(distance * tonnes for distance, tonnes, _ in legs)
    emissions_kg = sum(distance * rate for distance, _, rate in legs)
    return tonne_km, emissions_kg, Fraction(emissions_kg, tonne_km)


def main():
    # Both routes deliver the same 10 tonnes to the same destination.
    # Leg fields are distance in km, payload in tonnes, and kg CO2e per km.
    # Two identical 100 km legs form a loop before the delivery leg.
    delivery = (100, 10, 2)
    loop_leg = (100, 10, 1)
    baseline = measure([delivery])
    candidate = measure([loop_leg, loop_leg, delivery])
    base_work, base_kg, base_intensity = baseline
    cand_work, cand_kg, cand_intensity = candidate
    intensity_drop = 100 * (1 - cand_intensity / base_intensity)
    emissions_rise = 100 * Fraction(cand_kg - base_kg, base_kg)
    assert intensity_drop == Fraction(100, 3)
    assert emissions_rise == 100
    assert Fraction(cand_kg, 10) == 2 * Fraction(base_kg, 10)
    for label, (work, kg, intensity) in [('Baseline', baseline), ('Candidate', candidate)]:
        print(f'{label}: {work} tonne-km traveled, {kg} kg CO2e, {intensity} kg CO2e per traveled tonne-km')
    print(f'Traveled-tonne-km intensity falls by {intensity_drop}% while total emissions rise by {emissions_rise}%.')
    print(f'Emissions per tonne delivered rise from {Fraction(base_kg, 10)} to {Fraction(cand_kg, 10)} kg CO2e.')


if __name__ == '__main__':
    main()
