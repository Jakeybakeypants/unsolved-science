from math import isclose, sqrt


def solubility(temperature_c, pressure_mpa, temperature_coefficient, pressure_coefficient):
    x = (temperature_c - 400.0) / 200.0
    y = (pressure_mpa - 100.0) / 400.0
    return 0.0001 * 2.0 ** (temperature_coefficient * x + pressure_coefficient * y)


def main():
    # Synthetic equilibrium molality in mol/kg for a fixed phase and fluid composition.
    # All sampled states follow one coupled path across both stated ranges.
    states = [(400.0 + 200.0 * i / 20, 100.0 + 400.0 * i / 20) for i in range(21)]
    reference_model = (5, 1)
    competing_model = (1, 5)
    relative_errors = []
    for temperature, pressure in states:
        reference = solubility(temperature, pressure, *reference_model)
        candidate = solubility(temperature, pressure, *competing_model)
        relative_errors.append(abs(candidate / reference - 1.0))
    train_rmse = sqrt(sum(error * error for error in relative_errors[::2]) / 11)
    holdout_rmse = sqrt(sum(error * error for error in relative_errors[1::2]) / 10)
    assert max(relative_errors) < 1e-12

    low_pressure = [solubility(400.0, 100.0, *model) for model in (reference_model, competing_model)]
    high_pressure = [solubility(400.0, 500.0, *model) for model in (reference_model, competing_model)]
    pressure_ratios = [high / low for high, low in zip(high_pressure, low_pressure)]
    disagreement = high_pressure[1] / high_pressure[0]
    assert isclose(disagreement, 16.0)
    print(f'On-path relative RMSE: {train_rmse:.3e} across 11 training states and {holdout_rmse:.3e} across 10 held-out states')
    print('The two normalized predictor columns coincide on the path, so their rank is 1 of 2.')
    print(f'At 400 C, increasing pressure from 100 to 500 MPa multiplies solubility by {pressure_ratios[0]:.0f} or {pressure_ratios[1]:.0f}.')
    print(f'At 400 C and 500 MPa, predictions are {high_pressure[0]:.4g} and {high_pressure[1]:.4g} mol/kg, a {disagreement:.0f}-fold difference inside the stated P and T ranges.')


if __name__ == '__main__':
    main()
