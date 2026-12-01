from math import pi, sqrt


def amplitude(a, k):
    return 1.0 / complex(-1.0 / a, -k)


def elastic_cross_section(a, k):
    f = amplitude(a, k)
    return 4.0 * pi * (f.real * f.real + f.imag * f.imag)


def rmse(predicted, reference):
    return sqrt(sum((p - r) ** 2 for p, r in zip(predicted, reference)) / len(reference))


# Illustrative zero-range s-wave benchmark in atomic units.
# The catalog does not supply a runnable verifier or public baseline.
grid = [0.001 + 0.001 * i for i in range(200)]
a_ref, a_wrong, a_baseline = 8.0, -8.0, 4.0
reference = [elastic_cross_section(a_ref, k) for k in grid]
wrong = [elastic_cross_section(a_wrong, k) for k in grid]
baseline = [elastic_cross_section(a_baseline, k) for k in grid]
wrong_error = rmse(wrong, reference)
baseline_error = rmse(baseline, reference)
print(f'Elastic cross-section RMSE: wrong-pole model={wrong_error:.6g}, illustrative baseline={baseline_error:.6g} bohr^2')
assert wrong_error == 0.0 and baseline_error > 0.0

for label, a in [('reference', a_ref), ('wrong-pole model', a_wrong)]:
    for k in grid:
        s = 1.0 + 2j * k * amplitude(a, k)
        assert abs(abs(s) - 1.0) < 1e-12
    pole = 1j / a
    assert abs(-1.0 / a - 1j * pole) < 1e-12
    # The outgoing radial pole solution decays only when Im(k) is positive.
    has_bound_state = int(pole.imag > 0.0)
    print(f'{label}: a={a:+g} bohr, Im(k_pole)={pole.imag:+g} bohr^-1, bound states={has_bound_state}, Re(f) at k=0.05 is {amplitude(a, 0.05).real:+.6f} bohr')
    if has_bound_state:
        print(f'  Binding energy for unit reduced mass: {0.5 * pole.imag ** 2:.8f} hartree')

assert (1j / a_ref).imag > 0.0 > (1j / a_wrong).imag
assert amplitude(a_ref, 0.05).real == -amplitude(a_wrong, 0.05).real
print('The two unitary models have identical elastic cross sections but disagree on whether a bound state exists.')