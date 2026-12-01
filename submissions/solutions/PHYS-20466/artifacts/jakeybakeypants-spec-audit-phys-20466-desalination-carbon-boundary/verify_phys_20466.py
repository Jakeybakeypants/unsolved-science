from fractions import Fraction


FEED_VOLUME = 100
FEED_SALINITY = 35
PRODUCT_SALINITY = Fraction(1, 4)
GRID_FACTOR = Fraction(2, 5)


def membrane_observables(product_volume, membrane_kwh):
    brine_volume = FEED_VOLUME - product_volume
    brine_salinity = (FEED_VOLUME * FEED_SALINITY - product_volume * PRODUCT_SALINITY) / Fraction(brine_volume)
    assert product_volume + brine_volume == FEED_VOLUME
    assert product_volume * PRODUCT_SALINITY + brine_volume * brine_salinity == FEED_VOLUME * FEED_SALINITY
    return product_volume, brine_volume, PRODUCT_SALINITY, brine_salinity, membrane_kwh


def carbon_metrics(observables, auxiliary_kwh):
    product_volume, _, _, _, membrane_kwh = observables
    membrane_carbon = GRID_FACTOR * membrane_kwh
    plant_carbon = GRID_FACTOR * (membrane_kwh + auxiliary_kwh)
    return membrane_carbon, plant_carbon, plant_carbon / product_volume


def main():
    baseline = membrane_observables(40, 160)
    candidate_a = membrane_observables(50, 150)
    candidate_b = membrane_observables(50, 150)
    assert candidate_a == candidate_b
    assert candidate_a[0] > baseline[0]

    baseline_carbon = carbon_metrics(baseline, 20)
    carbon_a = carbon_metrics(candidate_a, 10)
    carbon_b = carbon_metrics(candidate_b, 50)
    assert baseline_carbon[0] == 64 and carbon_a[0] == carbon_b[0] == 60
    assert carbon_a[1] == 64 < baseline_carbon[1] == 72 < carbon_b[1] == 80
    assert carbon_a[2] == Fraction(32, 25) < carbon_b[2] == Fraction(8, 5) < baseline_carbon[2] == Fraction(9, 5)

    print('Equal 100 m3 feed batches with exact water and salt balances')
    print('Case        Product m3   Membrane kg CO2e   Plant kg CO2e   Plant kg CO2e/m3')
    for label, observables, metrics in (
        ('Baseline', baseline, baseline_carbon),
        ('Candidate A', candidate_a, carbon_a),
        ('Candidate B', candidate_b, carbon_b),
    ):
        membrane, plant, intensity = metrics
        print(f'{label:<12}{observables[0]:>10}{str(membrane):>19}{str(plant):>16}{str(intensity):>19}')
    print('Both candidates have identical membrane observables and produce 25% more water.')
    print('Both cut membrane emissions by 4 kg CO2e and plant emissions per m3.')
    print('Whole-plant emissions fall by 8 kg CO2e for A and rise by 8 kg CO2e for B.')
    print('Exact arithmetic leaves the result dependent on the emissions boundary and denominator.')


if __name__ == '__main__':
    main()
