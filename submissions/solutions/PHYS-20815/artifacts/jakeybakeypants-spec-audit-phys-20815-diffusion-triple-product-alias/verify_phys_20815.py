from math import exp, fsum, isclose, log, sqrt


def tail_slope(product, bulk_diffusivity, time):
    return (1.322 * sqrt(bulk_diffusivity / time) / product) ** (3.0 / 5.0)


def fit_product(depths, concentrations, bulk_diffusivity, time):
    x = [depth ** (6.0 / 5.0) for depth in depths]
    y = [log(value) for value in concentrations]
    x_bar = fsum(x) / len(x)
    y_bar = fsum(y) / len(y)
    slope = -fsum((a - x_bar) * (b - y_bar) for a, b in zip(x, y)) / fsum((a - x_bar) ** 2 for a in x)
    return 1.322 * sqrt(bulk_diffusivity / time) * slope ** (-5.0 / 3.0)


def main():
    bulk_diffusivity = 1e-20
    width = 5e-10
    families = [(2.0, 1e-15), (20.0, 1e-16)]
    products = [s * width * diffusivity for s, diffusivity in families]
    print('Specification counterexample: asymptotic Harrison B tracer-tail slopes')
    print('Synthetic observable, not a test of a deployed verifier')
    for time in (1e6, 4e6, 9e6):
        bulk_length = sqrt(bulk_diffusivity * time)
        alphas = [s * width / (2.0 * bulk_length) for s, _ in families]
        betas = [p / (2.0 * bulk_diffusivity * bulk_length) for p in products]
        assert max(alphas) < 0.1 and min(betas) > 10.0
        slopes = [tail_slope(p, bulk_diffusivity, time) for p in products]
        depth_scale = slopes[0] ** (-5.0 / 6.0)
        depths = [(2.0 + i / 10.0) * depth_scale for i in range(61)]
        tails = [[exp(-slope * depth ** (6.0 / 5.0)) for depth in depths] for slope in slopes]
        max_log_gap = max(abs(log(a) - log(b)) for a, b in zip(*tails))
        fits = [fit_product(depths, tail, bulk_diffusivity, time) for tail in tails]
        assert max_log_gap < 1e-12
        assert all(isclose(fit, target, rel_tol=1e-12) for fit, target in zip(fits, products))
        print(f't={time:.0f} s; max alpha={max(alphas):.3g}; min beta={min(betas):.3g}; max log-tail gap={max_log_gap:.3g}; fitted P={fits[0]:.6g}, {fits[1]:.6g} m^3/s')
    ratio = families[0][1] / families[1][1]
    assert isclose(ratio, 10.0)
    print(f'Same normalized tails at three durations; intrinsic D_gb differs by {ratio:.0f}x with width fixed.')


if __name__ == '__main__':
    main()
