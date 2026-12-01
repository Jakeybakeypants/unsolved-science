from math import isclose

E = 1.602176634e-19  # C
TEMPERATURES = (250, 275, 300, 350, 400)  # K


def transport_inputs(donors, other_acceptors, ga_vacancies):
    # Densities in cm^-3. Fixed charges are +1, -1, and -3.
    electrons = donors - other_acceptors - 3 * ga_vacancies
    scattering_density = donors + other_acceptors + 9 * ga_vacancies
    assert electrons > 0 and scattering_density > 0
    return electrons, scattering_density


def transport(temperature, electrons, scattering_density):
    # Illustrative single-band, unit-Hall-factor transport model.
    # Matthiessen rule with phonon and charge-squared impurity terms.
    t = temperature / 300
    mu_phonon = 160 * t ** -1.5
    mu_impurity = 240 * t ** 1.5 * (10**18 / scattering_density)
    mobility = 1 / (1 / mu_phonon + 1 / mu_impurity)
    conductivity = E * electrons * mobility
    hall_coefficient = -1 / (E * electrons)
    return conductivity, hall_coefficient


def main():
    low = (803 * 10**15, 700 * 10**15, 10**15)
    high = (506 * 10**15, 106 * 10**15, 100 * 10**15)
    delta = high[2] - low[2]
    assert tuple(b - a for a, b in zip(low, high)) == (-3 * delta, -6 * delta, delta)
    inputs_low = transport_inputs(*low)
    inputs_high = transport_inputs(*high)
    assert inputs_low == inputs_high == (10**17, 1512 * 10**15)
    print('Synthetic identifiability test, not a material calibration or adapter run')
    print(f'Identical carrier density: {inputs_low[0]:.3e} cm^-3')
    print(f'Identical charge-squared scattering density: {inputs_low[1]:.3e} cm^-3')
    print('T_K  sigma_low_S_per_cm  sigma_high_S_per_cm  RH_low_cm3_per_C  RH_high_cm3_per_C')
    max_relative_difference = 0.0
    for temperature in TEMPERATURES:
        a = transport(temperature, *inputs_low)
        b = transport(temperature, *inputs_high)
        max_relative_difference = max(max_relative_difference, *(abs(x - y) / abs(x) for x, y in zip(a, b)))
        print(f'{temperature:3d}  {a[0]:18.9f}  {b[0]:19.9f}  {a[1]:16.9f}  {b[1]:17.9f}')
    shares = tuple(3 * v / (a + 3 * v) for _, a, v in (low, high))
    ratio = high[2] / low[2]
    assert ratio == 100 and max_relative_difference == 0
    assert shares[0] < 0.01 and shares[1] > 0.70
    assert isclose(transport(300, *inputs_low)[1], -62.4150907446, rel_tol=1e-10)
    print(f'Maximum relative difference across all transport readings: {max_relative_difference:.1e}')
    print(f'Ga vacancy density ratio: {ratio:.0f}x')
    print(f'Fraction of negative defect charge from Ga vacancies: {shares[0]:.2%} versus {shares[1]:.2%}')
    print('Exact null direction for (donors, other acceptors, Ga vacancies): (-3, -6, +1)')


if __name__ == '__main__':
    main()
