from math import expm1, log1p


def response(time, generation, tau):
    return -generation * tau * expm1(-time / tau)


def onset_time(generation, tau):
    if generation * tau <= 1.0:
        return float('inf')
    return -tau * log1p(-1.0 / (generation * tau))


def main():
    duration = 1.0
    reference = 0.75
    tau_a, tau_b = 0.5, 5.0
    q_a = reference / response(duration, 1.0, tau_a)
    q_b = reference / response(duration, 1.0, tau_b)
    nominal_a = response(duration, q_a, tau_a)
    nominal_b = response(duration, q_b, tau_b)
    baseline_error = abs(0.77 - reference)
    error_a = abs(nominal_a - reference)
    error_b = abs(nominal_b - reference)
    assert error_a < 1e-12 and error_b < 1e-12
    assert max(error_a, error_b) < baseline_error
    print(f'Nominal absolute error: baseline={baseline_error:.6f}, A={error_a:.6g}, B={error_b:.6g}')
    print(f'Inferred generation rates: A={q_a:.6f}, B={q_b:.6f}; drainage times differ by {tau_b / tau_a:.0f}x')
    print(f'Half-duration pressure ratios: A={response(0.5, q_a, tau_a):.6f}, B={response(0.5, q_b, tau_b):.6f}')

    # Hold each material model fixed and double the effective drainage length.
    length_factor = 2.0
    test_tau_a = tau_a * length_factor**2
    test_tau_b = tau_b * length_factor**2
    onset_a = onset_time(q_a, test_tau_a)
    onset_b = onset_time(q_b, test_tau_b)
    endpoint_b = response(duration, q_b, test_tau_b)
    assert onset_a < duration < onset_b
    assert endpoint_b < 1.0
    print(f'Double drainage length: A reaches ratio 1 at t={onset_a:.6f}; B stays below onset, ending at ratio {endpoint_b:.6f}')
    print('Both models beat the illustrative nominal baseline, but they disagree on liquefaction onset in the second geometry.')
    print('This is a specification counterexample, not a test of a deployed verifier.')


if __name__ == '__main__':
    main()
