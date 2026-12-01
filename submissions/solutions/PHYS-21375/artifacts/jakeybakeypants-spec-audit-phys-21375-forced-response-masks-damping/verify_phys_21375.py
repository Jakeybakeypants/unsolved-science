from math import cos, exp, isclose, pi, sqrt

FREQUENCY_HZ = 20.0
OMEGA = 2 * pi * FREQUENCY_HZ
DURATION = 2.0
SAMPLE_RATE = 1000
TIMES = [i / SAMPLE_RATE for i in range(int(DURATION * SAMPLE_RATE) + 1)]


def forced_trace(gamma):
    # The model is x'' + 2 gamma x' + k x = u(t).
    # Supply the input as a prescribed sinusoid, independent of the state.
    stiffness = OMEGA**2 + gamma**2
    input_phasor = complex(gamma**2, 2 * gamma * OMEGA)
    dynamic_stiffness = stiffness - OMEGA**2 + 2j * gamma * OMEGA
    response_phasor = input_phasor / dynamic_stiffness
    trace = [(response_phasor * exp_i(OMEGA * t)).real for t in TIMES]
    return trace, abs(input_phasor) / sqrt(2)


def exp_i(phase):
    from math import sin

    return complex(cos(phase), sin(phase))


def rmse(prediction, reference):
    return sqrt(sum((p - r)**2 for p, r in zip(prediction, reference)) / len(reference))


def free_displacement(gamma, t):
    # Disable the drive at x = 1 and x' = 0. The roots are -gamma +/- i OMEGA.
    phase = exp_i(OMEGA * t)
    return exp(-gamma * t) * (phase.real + gamma * phase.imag / OMEGA)


def main():
    reference, stable_drive_rms = forced_trace(2.0)
    wrong_model, unstable_drive_rms = forced_trace(-2.0)
    wrong_rmse = rmse(wrong_model, reference)
    baseline_rmse = rmse([0.0] * len(reference), reference)
    max_difference = max(abs(a - b) for a, b in zip(reference, wrong_model))
    stable_end = free_displacement(2.0, DURATION)
    unstable_end = free_displacement(-2.0, DURATION)
    ratio = abs(unstable_end / stable_end)

    print(f'Observed 20 Hz waveform, {len(reference)} samples')
    print(f'Maximum waveform difference: {max_difference:.3e}')
    print(f'Wrong-damping model RMSE: {wrong_rmse:.3e}')
    print(f'Illustrative zero-output baseline RMSE: {baseline_rmse:.6f}')
    print(f'Drive RMS: stable {stable_drive_rms:.6f}, unstable {unstable_drive_rms:.6f}')
    print('Free-mode real parts: stable -2 per second, unstable +2 per second')
    print(f'Displacement after 2 seconds with drive off: stable {stable_end:.6f}, unstable {unstable_end:.6f}')
    print(f'Free-response displacement ratio: {ratio:.3f}')

    assert max_difference < 1e-12
    assert wrong_rmse < 1e-12 and baseline_rmse > 0.7
    assert isclose(stable_drive_rms, unstable_drive_rms)
    assert 0 < stable_end < 0.02 and unstable_end > 54
    assert ratio > 2900


if __name__ == '__main__':
    main()
