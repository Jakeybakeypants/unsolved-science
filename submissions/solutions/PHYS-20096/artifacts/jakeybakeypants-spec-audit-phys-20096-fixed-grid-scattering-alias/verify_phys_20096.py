from math import cos, pi, sqrt


GRID_INTERVALS = 16


def rayleigh(mu):
    return 0.375 * (1.0 + mu * mu)


def baseline(mu):
    return 0.5


def aliased(mu):
    phase = pi * GRID_INTERVALS * (mu + 1.0)
    return rayleigh(mu) + 0.18 * (cos(phase) - cos(2.0 * phase))


def rmse(model, points):
    return sqrt(sum((model(mu) - rayleigh(mu)) ** 2 for mu in points) / len(points))


def integrate(model):
    intervals = 4096
    step = 2.0 / intervals
    total = model(-1.0) + model(1.0)
    for index in range(1, intervals):
        weight = 4 if index % 2 else 2
        total += weight * model(-1.0 + step * index)
    return total * step / 3.0


def main():
    public = [-1.0 + 2.0 * index / GRID_INTERVALS for index in range(GRID_INTERVALS + 1)]
    midpoints = [-1.0 + 2.0 * (index + 0.5) / GRID_INTERVALS for index in range(GRID_INTERVALS)]
    dense = [-1.0 + 2.0 * (index + 0.5) / 4096 for index in range(4096)]

    public_baseline = rmse(baseline, public)
    public_alias = rmse(aliased, public)
    midpoint_alias = rmse(aliased, midpoints)
    dense_baseline = rmse(baseline, dense)
    dense_alias = rmse(aliased, dense)
    mass = integrate(aliased)
    lower_bound = 0.375 - 2.0 * 0.18

    assert lower_bound > 0.0
    assert abs(mass - 1.0) < 1e-12
    assert public_alias < 1e-12 < public_baseline
    assert abs(midpoint_alias - 0.36) < 1e-12
    assert abs(dense_alias - 0.18) < 1e-12
    assert dense_alias > dense_baseline

    print(f'Public-grid RMSE: baseline {public_baseline:.8f}, candidate {public_alias:.8f}')
    print(f'Interleaved midpoint RMSE: candidate {midpoint_alias:.8f}')
    print(f'Dense-grid RMSE: baseline {dense_baseline:.8f}, candidate {dense_alias:.8f}')
    print(f'Candidate normalization: {mass:.12f}')
    print(f'Analytical lower bound on candidate density: {lower_bound:.6f}')


if __name__ == '__main__':
    main()
