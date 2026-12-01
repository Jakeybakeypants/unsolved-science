from math import exp, isclose

GAS_CONSTANT = 8.314462618
REFERENCE_TEMPERATURE = 800.0
HOLDOUT_TEMPERATURE = 1000.0
STRESS_EXPONENT = 5
REFERENCE_RATE = 1e-8
LOW_ENERGY = 100_000.0
HIGH_ENERGY = 200_000.0


def prefactor(activation_energy):
    return REFERENCE_RATE * exp(
        activation_energy / (GAS_CONSTANT * REFERENCE_TEMPERATURE)
    )


def creep_rate(stress_mpa, temperature, activation_energy, amplitude):
    return amplitude * (stress_mpa / 100.0) ** STRESS_EXPONENT * exp(
        -activation_energy / (GAS_CONSTANT * temperature)
    )


def main():
    low_amplitude = prefactor(LOW_ENERGY)
    high_amplitude = prefactor(HIGH_ENERGY)
    stresses = (50.0, 75.0, 100.0, 125.0, 150.0)
    relative_errors = []
    for stress in stresses:
        reference = creep_rate(stress, REFERENCE_TEMPERATURE, LOW_ENERGY, low_amplitude)
        candidate = creep_rate(stress, REFERENCE_TEMPERATURE, HIGH_ENERGY, high_amplitude)
        relative_errors.append(abs(candidate / reference - 1.0))

    max_error = max(relative_errors)
    reference_holdout = creep_rate(100.0, HOLDOUT_TEMPERATURE, LOW_ENERGY, low_amplitude)
    candidate_holdout = creep_rate(100.0, HOLDOUT_TEMPERATURE, HIGH_ENERGY, high_amplitude)
    holdout_ratio = candidate_holdout / reference_holdout
    expected_ratio = exp((HIGH_ENERGY - LOW_ENERGY) / GAS_CONSTANT * (
        1.0 / REFERENCE_TEMPERATURE - 1.0 / HOLDOUT_TEMPERATURE
    ))

    assert max_error < 1e-12
    assert holdout_ratio > 20.0
    assert isclose(holdout_ratio, expected_ratio, rel_tol=1e-12)
    print(f'800 K sweep from 50 to 150 MPa, maximum relative rate difference: {max_error:.3e}')
    print(f'Activation energies: {LOW_ENERGY / 1000:g} and {HIGH_ENERGY / 1000:g} kJ/mol')
    print(f'Prefactor ratio: {high_amplitude / low_amplitude:.4g}')
    print(f'1000 K holdout at 100 MPa: {reference_holdout:.6e} vs {candidate_holdout:.6e} per second')
    print(f'Holdout rate ratio: {holdout_ratio:.4f}')


if __name__ == '__main__':
    main()
