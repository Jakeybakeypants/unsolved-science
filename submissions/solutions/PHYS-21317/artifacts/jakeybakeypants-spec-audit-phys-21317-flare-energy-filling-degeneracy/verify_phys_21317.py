from fractions import Fraction


def main():
    # Fully ionized hydrogen at a fixed electron and ion temperature.
    # In the optically thin, low-density thermal free-free model,
    # every spectral bin at fixed temperature scales with emission measure.
    volume = 10**27  # cm cubed, geometric volume
    temperature = 10**7  # kelvin
    k_b = Fraction(1380649, 10**22)  # erg per kelvin
    states = [(10**10, Fraction(1)), (10**11, Fraction(1, 100))]
    emission_measures = []
    energies = []
    for density, filling in states:
        assert 0 < filling <= 1
        emitting_volume = filling * volume
        emission_measure = density**2 * emitting_volume
        energy = 3 * density * k_b * temperature * emitting_volume
        emission_measures.append(emission_measure)
        energies.append(energy)
        print(f'n_e={density} cm^-3, filling={filling}, EM={emission_measure} cm^-3, U={energy} erg')

    # Equality of the common multiplier implies equality for every
    # channel coefficient, without approximating a spectral response.
    assert emission_measures[0] == emission_measures[1] == 10**47
    low, high = sorted(energies)
    assert high / low == 10
    # Any single estimate for the shared input must serve both states.
    # The optimal estimate equalizes the two relative errors.
    estimate = 2 * low * high / (low + high)
    bound = (high - low) / (high + low)
    assert (estimate - low) / low == (high - estimate) / high == bound == Fraction(9, 11)
    print('Exact forward-model mismatch in every continuum bin: 0')
    print(f'Thermal energy ratio at identical observables: {high / low}')
    print(f'Best possible worst-case relative error for a single estimate: {bound} ({float(bound):.2%})')


if __name__ == '__main__':
    main()
