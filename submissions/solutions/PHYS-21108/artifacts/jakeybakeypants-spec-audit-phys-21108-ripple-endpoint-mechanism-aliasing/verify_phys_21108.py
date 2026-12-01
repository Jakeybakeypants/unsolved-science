from math import cos, sqrt, tau


def simulate(initial_nm, pulses, gain, drive_nm):
    amplitude = initial_nm
    for _ in range(pulses):
        amplitude = gain * amplitude + drive_nm
    return amplitude


def profile(amplitude_nm, period_nm, points=128):
    return [amplitude_nm * cos(tau * (4 * period_nm * j / points) / period_nm) for j in range(points)]


def rmse(a, b):
    return sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


def main():
    pulses = 20
    period_nm = 800.0
    seed_nm = 1.0
    target_nm = 64.0
    stable_gain = 0.25 ** (1.0 / pulses)
    feedback_gain = (target_nm / seed_nm) ** (1.0 / pulses)
    stable_memory = stable_gain ** pulses
    stable_fixed_point = (target_nm - stable_memory * seed_nm) / (1.0 - stable_memory)
    stable_drive = (1.0 - stable_gain) * stable_fixed_point

    forced = simulate(seed_nm, pulses, stable_gain, stable_drive)
    feedback = simulate(seed_nm, pulses, feedback_gain, 0.0)
    endpoint_error = rmse(profile(forced, period_nm), profile(feedback, period_nm))
    print(f'Nominal endpoint after {pulses} pulses at {period_nm:.0f} nm period: forced={forced:.6f} nm, feedback={feedback:.6f} nm')
    print(f'Full endpoint height-map RMSE: {endpoint_error:.3e} nm')

    forced_test = simulate(2.0 * seed_nm, pulses, stable_gain, stable_drive)
    feedback_test = simulate(2.0 * seed_nm, pulses, feedback_gain, 0.0)
    test_error = rmse(profile(forced_test, period_nm), profile(feedback_test, period_nm))
    sensitivity_ratio = (feedback_test - feedback) / (forced_test - forced)
    print(f'Doubled seed, no refit: forced={forced_test:.6f} nm, feedback={feedback_test:.6f} nm')
    print(f'Intervention height-map RMSE: {test_error:.6f} nm')
    print(f'Ratio of endpoint seed sensitivities: {sensitivity_ratio:.1f}')

    assert stable_gain < 1.0 < feedback_gain
    assert endpoint_error < 1e-10
    assert abs(forced_test - 64.25) < 1e-10
    assert abs(feedback_test - 128.0) < 1e-10
    assert test_error > 45.0
    assert abs(sensitivity_ratio - 256.0) < 1e-8


if __name__ == '__main__':
    main()
