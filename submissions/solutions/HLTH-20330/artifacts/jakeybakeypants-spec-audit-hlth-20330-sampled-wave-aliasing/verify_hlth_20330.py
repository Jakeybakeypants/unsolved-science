from math import cos, isclose, tau


def samples(mode, grid, frames):
    # Exact wave cos(2*pi*mode*(x-t)) sampled at x=i/grid, t=j/grid.
    # Reduce the phase modulo one cycle before floating-point evaluation.
    return [cos(tau * (((mode * (i - j)) % grid) / grid))
            for j in range(frames) for i in range(grid)]


def mse(a, b):
    assert len(a) == len(b) and len(a) > 0
    return sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)


def main():
    coarse = 16
    fine = 128
    true_mode = 17
    predicted_mode = 1
    true_wave = samples(true_mode, coarse, coarse)
    predicted_wave = samples(predicted_mode, coarse, coarse)
    baseline_mse = mse(true_wave, [0.0] * len(true_wave))
    candidate_mse = mse(true_wave, predicted_wave)
    dense_mse = mse(samples(true_mode, fine, 1), samples(predicted_mode, fine, 1))
    true_wavelength = 1 / true_mode
    predicted_wavelength = 1 / predicted_mode
    wavelength_ratio = predicted_wavelength / true_wavelength
    assert true_wave == predicted_wave
    assert candidate_mse == 0.0 and candidate_mse < baseline_mse
    assert isclose(baseline_mse, 0.5, rel_tol=1e-12)
    assert isclose(dense_mse, 1.0, rel_tol=1e-12)
    assert isclose(wavelength_ratio, 17.0, rel_tol=1e-12)
    print(f'Coarse observations: {len(true_wave)} identical space-time values')
    print(f'Coarse field MSE: baseline={baseline_mse:.6f}, wrong wave={candidate_mse:.6f}')
    print(f'Fine-grid field MSE at t=0: {dense_mse:.6f}')
    print(f'Fundamental wavelengths: true={true_wavelength:.9f}, reported={predicted_wavelength:.9f}')
    print(f'Reported wavelength is {wavelength_ratio:.0f} times the true wavelength')


if __name__ == '__main__':
    main()
