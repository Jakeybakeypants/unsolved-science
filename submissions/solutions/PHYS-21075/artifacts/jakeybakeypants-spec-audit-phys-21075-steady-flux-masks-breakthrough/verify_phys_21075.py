from math import exp, fsum, isclose, pi


def steady_flux(diffusivity, partition, thickness, upstream_concentration):
    return diffusivity * partition * upstream_concentration / thickness


def downstream_flux_fraction(diffusivity, thickness, exposure_time):
    # Initially clean slab, fixed upstream concentration, perfect downstream sink.
    # This series gives downstream flux divided by its steady-state value.
    scaled_time = diffusivity * exposure_time / thickness**2
    return fsum([1.0] + [
        2.0 * (-1)**mode * exp(-mode**2 * pi**2 * scaled_time)
        for mode in range(1, 101)
    ])


def main():
    thickness = 1e-4  # m
    upstream_concentration = 1.0  # mol per cubic meter
    exposure_time = 20000.0  # s
    fluxes = []
    fractions = []
    for name, diffusivity, partition in (
        ('slow', 1e-14, 1.0),
        ('fast', 1e-12, 0.01),
    ):
        flux = steady_flux(diffusivity, partition, thickness, upstream_concentration)
        fraction = downstream_flux_fraction(diffusivity, thickness, exposure_time)
        time_lag = thickness**2 / (6.0 * diffusivity)
        fluxes.append(flux)
        fractions.append(fraction)
        print(f'{name}: steady flux={flux:.6e} mol/(m^2 s), time lag={time_lag:.2f} s, flux at {exposure_time:g} s={flux * fraction:.6e} mol/(m^2 s)')

    ratio = (fluxes[1] * fractions[1]) / (fluxes[0] * fractions[0])
    service_limit = 1e-12  # illustrative maximum flux in mol/(m^2 s)
    print(f'Fast/slow flux ratio at {exposure_time:g} s: {ratio:.0f}')
    print(f'Illustrative service limit: {service_limit:.1e} mol/(m^2 s)')
    for name, flux, fraction in zip(('slow', 'fast'), fluxes, fractions):
        verdict = 'PASS' if flux * fraction <= service_limit else 'FAIL'
        print(f'{name}: {verdict}')

    assert isclose(fluxes[0], fluxes[1], rel_tol=1e-12, abs_tol=0.0)
    assert 0.0 < fluxes[0] * fractions[0] < service_limit < fluxes[1] * fractions[1]
    assert ratio > 30000


if __name__ == '__main__':
    main()
