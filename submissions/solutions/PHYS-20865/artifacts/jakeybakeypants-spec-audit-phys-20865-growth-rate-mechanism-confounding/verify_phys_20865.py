def growth(bulk, surface_rate, transport_rate):
    interface = transport_rate * bulk / (surface_rate + transport_rate)
    return surface_rate * interface, interface


def main():
    a = (1.25, 5.0)
    b = (5.0, 1.25)
    concentrations = [i / 16 for i in range(1, 65)]
    baseline_gap = max(abs(growth(c, *a)[0] - growth(c, *b)[0]) for c in concentrations)
    ja, ca = growth(1.0, *a)
    jb, cb = growth(1.0, *b)
    test_a = growth(1.0, a[0], 2 * a[1])[0]
    test_b = growth(1.0, b[0], 2 * b[1])[0]
    print(f'Baseline: {len(concentrations)} concentrations; max absolute growth-flux difference = {baseline_gap:.3g}')
    print(f'At unit bulk concentration: growth fluxes = {ja:.6f}, {jb:.6f}; interface concentrations = {ca:.6f}, {cb:.6f}')
    print(f'Surface share of total resistance: A = {ja / a[0]:.0%}; B = {jb / b[0]:.0%}')
    print(f'After doubling only the transport coefficient: flux A = {test_a:.6f}; flux B = {test_b:.6f}; B/A = {test_b / test_a:.6f}')
    assert baseline_gap < 1e-12
    assert ca > 0.5 > cb
    assert abs(test_b / test_a - 1.5) < 1e-12


if __name__ == '__main__':
    main()
