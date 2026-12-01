from math import isclose, sin, sqrt


def ring(rotation_ratio):
    # Rotate diag(2, 1) without changing its zero-flux eigenvalues.
    scale = sqrt(1 + rotation_ratio ** 2)
    c, s = rotation_ratio / scale, 1 / scale
    return 1 + c * c, 1 + s * s, c * s


def invariants(hops, phi):
    a, d, b = hops
    # The bipartite hopping block has diagonal entries a and d,
    # and off-diagonal entries b and b times the flux phase.
    trace = a * a + d * d + 2 * b * b
    product = a * d * b * b
    det_sq = (a * d - b * b) ** 2 + 4 * product * sin(phi / 2) ** 2
    return trace, det_sq, product


def spectrum(hops):
    trace, det_sq, _ = invariants(hops, 0)
    split = sqrt(trace * trace - 4 * det_sq)
    hi = sqrt((trace + split) / 2)
    lo = sqrt((trace - split) / 2)
    return (-hi, -lo, lo, hi)


def energy(hops, phi):
    trace, det_sq, _ = invariants(hops, phi)
    # Four spinful electrons doubly occupy the two negative levels.
    return -2 * sqrt(trace + 2 * sqrt(det_sq))


def curvature(hops):
    trace, det_sq, product = invariants(hops, 0)
    return -2 * product / (sqrt(det_sq) * sqrt(trace + 2 * sqrt(det_sq)))


def main():
    results = []
    for label, ratio in [('strong response', 1), ('weak response', 1000)]:
        hops = ring(ratio)
        assert min(hops) > 0
        levels = spectrum(hops)
        assert all(isclose(x, y, abs_tol=1e-12) for x, y in zip(levels, (-2, -1, 1, 2)))
        e0 = energy(hops, 0)
        kappa = curvature(hops)
        h = 0.05
        fd = (energy(hops, h) - 2 * e0 + energy(hops, -h)) / (h * h)
        assert isclose(kappa, fd, rel_tol=0.001)
        results.append(abs(kappa))
        print(f'{label}: 4 pi electrons; levels={tuple(round(x, 10) for x in levels)}; gap={levels[2] - levels[1]:.10f}; E(0)={e0:.10f}')
        print(f'  hoppings around ring: {hops[0]:.9g}, {hops[2]:.9g}, {hops[1]:.9g}, {hops[2]:.9g}')
        print(f'  flux curvature: {kappa:.9g}; finite difference: {fd:.9g}')
    factor = results[0] / results[1]
    assert factor > 250000
    print(f'Identical electron count and zero-flux spectrum; flux-response magnitudes differ by {factor:,.0f}x.')


if __name__ == '__main__':
    main()
