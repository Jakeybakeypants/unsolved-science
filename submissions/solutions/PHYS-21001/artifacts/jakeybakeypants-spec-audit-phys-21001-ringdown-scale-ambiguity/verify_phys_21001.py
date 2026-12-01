from math import cos, exp, hypot, pi, sin, sqrt


def ringdown(model, t, x0, v0):
    m, c, k = model
    decay = c / (2.0 * m)
    wd = sqrt(k / m - decay ** 2)
    return exp(-decay * t) * (x0 * cos(wd * t) + (v0 + decay * x0) * sin(wd * t) / wd)


def driven_amplitude(model, omega, force):
    m, c, k = model
    return force / hypot(k - m * omega ** 2, c * omega)


def main():
    omega = 2.0 * pi * 100_000.0
    mass = 1e-12
    reference = (mass, mass * omega / 50.0, mass * omega ** 2)
    alternative = tuple(10.0 * p for p in reference)
    sample_rate = 6_400_000.0
    initial_states = ((1e-8, 0.0), (0.0, 4e-3), (-6e-9, 2e-3))
    max_error = 0.0
    for x0, v0 in initial_states:
        for i in range(8192):
            t = i / sample_rate
            observed = ringdown(reference, t, x0, v0)
            predicted = ringdown(alternative, t, x0, v0)
            max_error = max(max_error, abs(observed - predicted))

    force = 1e-12
    a = driven_amplitude(reference, omega, force)
    b = driven_amplitude(alternative, omega, force)
    print(f'Unforced displacement: {len(initial_states) * 8192} samples, max difference {max_error:.3e} m')
    print(f'Masses: {reference[0]:.3e} kg versus {alternative[0]:.3e} kg')
    print(f'Same calibrated 1 pN drive at 100 kHz: {a * 1e12:.3f} pm versus {b * 1e12:.3f} pm')
    print(f'Driven amplitude ratio: {a / b:.6f}; alternative relative error: {abs(a - b) / a:.1%}')
    print('Both unforced traces pass the illustrative 5 pm tolerance; the alternative fails it on the driven amplitude.')
    assert max_error < 1e-20
    assert abs(a / b - 10.0) < 1e-12
    assert abs(a - b) > 5e-12


if __name__ == '__main__':
    main()
