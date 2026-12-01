from fractions import Fraction
from math import sqrt

# Rigid, frictionless disks on an 8 by 8 periodic triangular lattice.
# Each site owns one bond in each of three positive lattice directions.
# Force magnitudes are integers in tenths of a force unit.
n = 8
sites = [(i, j) for i in range(n) for j in range(n)]
steps = [(1, 0), (0, 1), (-1, 1)]
# Cartesian direction components scaled by 2 and 2/sqrt(3), respectively.
scaled_dirs = [(2, 0), (1, 1), (-1, 1)]
unit_dirs = [(x / 2, y * sqrt(3) / 2) for x, y in scaled_dirs]
area = n * n * sqrt(3) / 2


def measure(horizontal_even, horizontal_odd, diagonal):
    forces = {(i, j): (horizontal_even if j % 2 == 0 else horizontal_odd,
                        diagonal, diagonal) for i, j in sites}
    assert all(f > 0 for row in forces.values() for f in row)
    for i, j in sites:
        rx = ry = 0
        for k, (di, dj) in enumerate(steps):
            incoming = forces[((i - di) % n, (j - dj) % n)][k]
            diff = incoming - forces[(i, j)][k]
            x, y = scaled_dirs[k]
            rx += diff * x
            ry += diff * y
        assert (rx, ry) == (0, 0)
    totals = tuple(sum(row[k] for row in forces.values()) for k in range(3))
    stress = tuple(sum(total * u[a] * u[b] for total, u in zip(totals, unit_dirs))
                   / (10 * area) for a, b in [(0, 0), (0, 1), (1, 0), (1, 1)])
    weak = Fraction(sum(f < 5 for row in forces.values() for f in row), 3 * n * n)
    return totals, stress, weak


reference = measure(1, 19, 10)
uniform = measure(10, 10, 10)
baseline = measure(3, 21, 9)
assert reference[0] == uniform[0]
assert reference[2] == baseline[2] == Fraction(1, 6)
assert uniform[2] == 0


def errors(result):
    stress_error = sqrt(sum((x - y)**2 for x, y in zip(result[1], reference[1]))
                        / sum(y*y for y in reference[1]))
    return stress_error, abs(result[2] - reference[2])


be, bw = errors(baseline)
ue, uw = errors(uniform)
assert ue == 0 and abs(be - 0.1) < 1e-12
assert ue < be and uw > bw
print('Illustrative scoring rule, not a live verifier run')
print('All three networks have 192 positive contacts and exact force balance at all 64 sites.')
print('Reference and uniform directional force totals in tenths:', reference[0])
print('Reference and uniform stress (xx, xy, yx, yy):', reference[1])
print(f'Baseline: relative stress error {be:.6f}; weak-contact fraction error {bw}')
print(f'Uniform:  relative stress error {ue:.6f}; weak-contact fraction error {uw}')
print('Strict ranking reversal: uniform wins on stress, baseline wins on weak-contact statistics.')
