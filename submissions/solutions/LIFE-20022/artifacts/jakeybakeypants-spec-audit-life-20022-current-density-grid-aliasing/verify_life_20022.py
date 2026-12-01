from math import cos, fsum, isclose, pi, sin

# Length is measured in units of the square averaging window's side.
# RMS current density is measured in units of a positive exposure limit.
def uniform(x):
    return 0.5


def varying(x):
    # A smooth, positive z-directed current independent of y and z.
    return 0.5 + 4.0 * sin(pi * x) ** 2


def nodal_screen(profile):
    return 0.5 * (profile(0.0) + profile(1.0))


def exact_area_average(amplitude):
    # The y integral contributes a factor of one. Integrate sin(pi*x)^2 in x.
    def antiderivative(x):
        return x / 2.0 - sin(2.0 * pi * x) / (4.0 * pi)

    return 0.5 + amplitude * (antiderivative(1.0) - antiderivative(0.0))


def midpoint_area_average(profile, count):
    return fsum(profile((index + 0.5) / count) for index in range(count)) / count


limit = 1.0
for name, profile, amplitude in [('uniform', uniform, 0.0), ('varying', varying, 4.0)]:
    screened = nodal_screen(profile)
    exact = exact_area_average(amplitude)
    check = midpoint_area_average(profile, 4096)
    assert isclose(screened, 0.5, abs_tol=1e-12)
    assert isclose(check, exact, abs_tol=1e-12)
    assert (screened <= limit) and ((exact <= limit) == (amplitude == 0.0))
    print(f'{name}: nodal estimate={screened:.6f}, exact area average={exact:.6f}, fine quadrature={check:.6f}, limit={limit:.6f}')

# The same aliasing survives any uniform node count if spatial frequency is unrestricted.
for cells in (2, 8, 32):
    samples = [0.5 + 4.0 * sin(pi * cells * (index / cells)) ** 2 for index in range(cells + 1)]
    assert all(isclose(value, 0.5, abs_tol=1e-12) for value in samples)
    # sin squared integrates to one half over any integer number of periods.
    average = 0.5 + 2.0 - sin(2.0 * pi * cells) / (pi * cells)
    assert isclose(average, 2.5, abs_tol=1e-12)
    print(f'{cells + 1} uniform nodes: max sampled value={max(samples):.6f}, exact area average={average:.6f}')
