from math import fsum, isclose, sqrt


def velocity(y):
    return 6.0 * y * (1.0 - y)


def primitive(y):
    return y * y * (3.0 - 2.0 * y)


def rmse(prediction, reference):
    return sqrt(fsum((p - r) ** 2 for p, r in zip(prediction, reference)) / len(reference))


def particle_balance(inlet_flux, retention):
    caught = fsum(retention * q for q in inlet_flux)
    escaped = fsum((1.0 - retention) * q for q in inlet_flux)
    assert isclose(caught + escaped, fsum(inlet_flux), abs_tol=1e-12)
    return caught, escaped


def main():
    # Dimensionless unit-width slit with pressure-driven Stokes flow.
    # The pump and filter hydraulic resistance are held fixed. At dilute
    # concentration particles do not feed back on the fluid. The thin
    # filter retains a fraction of incident particles and transmits the rest.
    n = 4096
    grid = [(j + 0.5) / n for j in range(n)]
    reference = [velocity(y) for y in grid]
    exact_flow = [velocity(y) for y in grid]

    # Surrogate public baseline: four-cell linear interpolant normalized
    # to the same analytic water flux. Both profiles vanish at the walls.
    m = 4
    nodes = [velocity(i / m) for i in range(m + 1)]
    coarse_flux = fsum((nodes[i] + nodes[i + 1]) / (2 * m) for i in range(m))
    coarse_flow = []
    for y in grid:
        i = int(m * y)
        t = m * y - i
        coarse_flow.append(((1 - t) * nodes[i] + t * nodes[i + 1]) / coarse_flux)

    # Unit uniform inlet concentration: integrate incident particle flux
    # exactly in each strip. Captured flux then equals clearance rate.
    inlet = [primitive((i + 1) / n) - primitive(i / n) for i in range(n)]
    assert isclose(fsum(inlet), 1.0, abs_tol=1e-12)
    expected, expected_escape = particle_balance(inlet, 0.9)
    wrong, wrong_escape = particle_balance(inlet, 0.1)
    baseline_score = rmse(coarse_flow, reference)
    reference_model_score = rmse(exact_flow, reference)
    wrong_model_score = rmse(exact_flow, reference)
    relative_error = abs(wrong - expected) / expected

    print('Illustrative flow-only benchmark, not the pending repository adapter')
    print(f'Water volume flux: 1 for baseline and both candidates')
    print(f'Velocity RMSE: baseline={baseline_score:.8f}, correct retention={reference_model_score:.8f}, wrong retention={wrong_model_score:.8f}')
    print(f'Particle flux: inlet=1, reference captured={expected:.3f}, reference escaped={expected_escape:.3f}')
    print(f'Particle flux: inlet=1, candidate captured={wrong:.3f}, candidate escaped={wrong_escape:.3f}')
    print(f'Clearance is {expected / wrong:.1f}x too low ({relative_error:.2%} relative error) despite beating baseline')
    assert wrong_model_score == reference_model_score == 0.0 < baseline_score
    assert isclose(expected / wrong, 9.0, rel_tol=1e-12)
    assert relative_error > 0.88


if __name__ == '__main__':
    main()
