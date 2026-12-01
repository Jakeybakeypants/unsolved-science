from fractions import Fraction
from math import prod


def audit(n):
    grid = tuple(Fraction(k, n) for k in range(n + 1))
    zero = grid[0]
    witness = Fraction(1, 2 * n)

    def vanishing_polynomial(x):
        return prod(n * x - k for k in range(n + 1))

    assert witness not in grid
    scale = (1 + witness) / vanishing_polynomial(witness)

    def baseline(x, y):
        return -x, -y

    def modified(x, y):
        return -x + scale * vanishing_polynomial(x), -y

    original_table = {(x, y): baseline(x, y) for x in grid for y in grid}
    modified_table = {(x, y): modified(x, y) for x in grid for y in grid}
    assert original_table == modified_table
    at_origin = modified_table[zero, zero]
    gains = [modified_table[x, zero][0] - at_origin[0] for x in grid[1:]]
    gains += [modified_table[zero, y][1] - at_origin[1] for y in grid[1:]]
    best_grid_gain = max(gains)
    assert best_grid_gain == -Fraction(1, n)
    baseline_gain = baseline(witness, zero)[0] - baseline(zero, zero)[0]
    modified_gain = modified(witness, zero)[0] - at_origin[0]
    assert baseline_gain == -witness
    assert modified_gain == 1
    print(f'n={n}: {len(original_table)} identical exact payoff pairs; '
          f'{len(gains)} nontrivial grid deviations; best grid gain={best_grid_gain}')
    print(f'  At x={witness}: baseline deviation gain={baseline_gain}, '
          f'modified deviation gain={modified_gain} (exact)')


if __name__ == '__main__':
    for resolution in (8, 32, 64):
        audit(resolution)
