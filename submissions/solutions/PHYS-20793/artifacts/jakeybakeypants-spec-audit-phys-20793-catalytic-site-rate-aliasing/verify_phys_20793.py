from fractions import Fraction


def turnover_rate(step_fraction, step_rate, terrace_rate):
    return step_fraction * step_rate + (1 - step_fraction) * terrace_rate


def main():
    # Illustrative differential kinetics at fixed temperature and reactant pressures.
    # Fractions count exposed metal sites and rates are per site per second.
    calibration_fraction = Fraction(1, 2)
    holdout_fraction = Fraction(4, 5)
    observed_rate = Fraction(5)
    candidates = {'step-dominant': (9, 1), 'terrace-dominant': (1, 9)}
    holdout_rates = {}

    for label, (step_rate, terrace_rate) in candidates.items():
        fit = turnover_rate(calibration_fraction, step_rate, terrace_rate)
        error = abs(fit - observed_rate)
        prediction = turnover_rate(holdout_fraction, step_rate, terrace_rate)
        holdout_rates[label] = prediction
        print(f'{label}: calibration rate={fit}, absolute error={error}, holdout rate={prediction} per second')
        assert error == 0

    gap = holdout_rates['step-dominant'] - holdout_rates['terrace-dominant']
    ratio = holdout_rates['step-dominant'] / holdout_rates['terrace-dominant']
    print(f'Holdout gap={gap} per second, rate ratio={ratio} ({float(ratio):.3f}x)')
    assert gap == Fraction(24, 5)
    assert ratio == Fraction(37, 13)
    assert holdout_rates['step-dominant'] > observed_rate > holdout_rates['terrace-dominant']

    # Under the shared-rate model, these two independently measured
    # site mixtures give two linearly independent rate equations.
    determinant = calibration_fraction - holdout_fraction
    print(f'Two-mixture design determinant={determinant}')
    assert determinant == Fraction(-3, 10)


if __name__ == '__main__':
    main()
