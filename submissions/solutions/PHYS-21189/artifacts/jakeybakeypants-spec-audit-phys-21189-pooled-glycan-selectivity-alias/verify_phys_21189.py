from math import isclose


def bound_fraction(free_a, free_b, kd_a, kd_b):
    weight = free_a / kd_a + free_b / kd_b
    return weight / (1.0 + weight)


def main():
    # Synthetic example: two linkage isomers compete for one receptor site.
    # The readout counts occupied receptors without resolving the bound isomer.
    # All concentrations and dissociation constants are in micromolar.
    equal_kd = 2.0 / (1.0 / 1.0 + 1.0 / 100.0)
    models = {
        'A selective': (1.0, 100.0),
        'B selective': (100.0, 1.0),
        'nonselective': (equal_kd, equal_kd),
    }
    totals = [10.0 ** (i / 100.0) for i in range(-400, 401)]
    curves = {
        name: [bound_fraction(c / 2, c / 2, *kd) for c in totals]
        for name, kd in models.items()
    }
    gap = max(max(point) - min(point) for point in zip(*curves.values()))
    print(f'Equal-free-concentration mixture: {len(totals)} doses over eight decades')
    print(f'Maximum difference across all three bulk occupancy curves: {gap:.3e}')
    print('Model          Kd_B/Kd_A    A-only at 1 uM    B-only at 1 uM')
    endpoints = {}
    for name, (kd_a, kd_b) in models.items():
        a = bound_fraction(1.0, 0.0, kd_a, kd_b)
        b = bound_fraction(0.0, 1.0, kd_a, kd_b)
        endpoints[name] = (a, b)
        print(f'{name:13s} {kd_b / kd_a:10.4f} {a:17.6f} {b:17.6f}')
    swing = abs(endpoints['A selective'][0] - endpoints['B selective'][0])
    print(f'Difference between opposite selectivity models in A-only occupancy: {swing:.6f}')
    assert gap < 1e-14
    assert swing > 0.49
    assert isclose(*endpoints['nonselective'], rel_tol=1e-14)


if __name__ == '__main__':
    main()
