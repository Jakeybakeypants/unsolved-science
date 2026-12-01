from math import isclose


def excess_energy_density(diameters_nm, number_fractions, weight_by_volume):
    weights = [
        fraction * diameter**3 if weight_by_volume else fraction
        for diameter, fraction in zip(diameters_nm, number_fractions, strict=True)
    ]
    # A sphere has area-to-volume ratio 6/D. With surface energy 1 J/m^2
    # and D in nm, its excess energy density is 6000/D in MJ/m^3.
    return sum(
        weight * 6000.0 / diameter
        for diameter, weight in zip(diameters_nm, weights, strict=True)
    ) / sum(weights)


def main():
    fractions = (0.5, 0.5)
    diameters = (10.0, 30.0)
    mean_diameter = sum(d * f for d, f in zip(diameters, fractions, strict=True))
    threshold = 250.0
    for diameter in (5.0, 20.0, 100.0):
        assert isclose(
            excess_energy_density((diameter,), (1.0,), False),
            excess_energy_density((diameter,), (1.0,), True),
        )

    number_mean = excess_energy_density(diameters, fractions, False)
    volume_mean = excess_energy_density(diameters, fractions, True)
    assert isclose(number_mean, 400.0)
    assert isclose(volume_mean, 1500.0 / 7.0)
    assert volume_mean < threshold < number_mean

    print(f'Same batch: equal counts at 10 and 30 nm, mean diameter {mean_diameter:g} nm')
    print(f'Number-average particle excess: {number_mean:.3f} MJ/m^3 (above threshold)')
    print(f'Total excess per metal volume: {volume_mean:.3f} MJ/m^3 (below threshold)')
    print(f'Threshold: {threshold:g} MJ/m^3')
    print('Both metrics agree on the monodisperse controls.')

    # Scaling all diameters by s divides both densities by s.
    number_crossing = mean_diameter * number_mean / threshold
    volume_crossing = mean_diameter * volume_mean / threshold
    assert isclose(number_crossing / volume_crossing, 28.0 / 15.0)
    print(f'Crossover mean diameters: {number_crossing:.3f} nm and {volume_crossing:.3f} nm')
    print(f'Crossover ratio: {number_crossing / volume_crossing:.3f}')


if __name__ == '__main__':
    main()
