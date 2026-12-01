from cmath import exp
from math import cos, pi, sin, sqrt


def field(contrast, position, wavevector_differences):
    x, y = position
    return tuple(contrast * exp(1j * (qx * x + qy * y))
                 for qx, qy in wavevector_differences)


def rms_error(predicted, observed):
    return sqrt(sum(abs(a - b) ** 2 for a, b in zip(predicted, observed))
                / len(observed))


def main():
    # Scattered far field of one isotropic point target in the Born model.
    # Lengths are measured in reference wavelengths.
    wavevector_differences = [
        (k * (cos(inc) - cos(rec)), k * (sin(inc) - sin(rec)))
        for k in (2 * pi, 3 * pi, 4 * pi)
        for inc in (0.0, 0.7, 1.9, 3.1)
        for rec in (2 * pi * j / 32 for j in range(32))
    ]
    truth = (0.0, 0.0)
    shifted = (3.0, 4.0)
    observed = field(1.0, truth, wavevector_differences)
    baseline = field(0.9, truth, wavevector_differences)
    candidate = field(1.0, shifted, wavevector_differences)
    observed_amplitude = tuple(map(abs, observed))
    baseline_error = rms_error(tuple(map(abs, baseline)), observed_amplitude)
    candidate_error = rms_error(tuple(map(abs, candidate)), observed_amplitude)
    complex_error = rms_error(candidate, observed)
    print(f'Amplitude samples: {len(observed)}')
    print(f'Amplitude RMSE, illustrative baseline: {baseline_error:.6f}')
    print(f'Amplitude RMSE, shifted candidate: {candidate_error:.3e}')
    print(f'Location error, baseline: 0 reference wavelengths')
    print(f'Location error, shifted candidate: 5 reference wavelengths')
    print(f'Complex-field RMSE, shifted candidate: {complex_error:.6f}')
    print('Any single position estimate from these identical ideal amplitudes has worst-case location error of at least 2.5 reference wavelengths over the two truths.')
    assert abs(baseline_error - 0.1) < 1e-12
    assert candidate_error < 1e-12
    assert complex_error > 0.5


if __name__ == '__main__':
    main()
