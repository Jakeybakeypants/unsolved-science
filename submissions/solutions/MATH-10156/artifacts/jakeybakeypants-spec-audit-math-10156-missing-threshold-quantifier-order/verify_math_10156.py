from itertools import combinations, product
from math import gcd


def audit_grid(side):
    grid = set(product(range(side), repeat=2))
    parity_classes = {}
    for x, y in grid:
        parity_classes.setdefault((x % 2, y % 2), []).append((x, y))

    blocked_pairs = 0
    for points in parity_classes.values():
        for p, q in combinations(points, 2):
            midpoint = ((p[0] + q[0]) // 2, (p[1] + q[1]) // 2)
            assert midpoint in grid and midpoint != p and midpoint != q
            blocked_pairs += 1

    # The midpoint check bounds every visibility clique by four vertices.
    # The unit square attains four because each segment has coprime coordinate differences.
    square = set(product(range(2), repeat=2))
    assert square <= grid and len(square) == len(parity_classes) == 4
    assert all(gcd(abs(p[0] - q[0]), abs(p[1] - q[1])) == 1
               for p, q in combinations(square, 2))

    # Nonvertical lines meet each column at most once. Vertical lines
    # meet each row at most once. A full row attains the resulting bound.
    assert len({x for x, _ in grid}) == len({y for _, y in grid}) == side
    assert sum(y == 0 for _, y in grid) == side
    assert len(grid) == side ** 2
    print(f'{side}x{side} grid, {len(grid)} points, maximum collinear count {side}, '
          f'visibility clique number 4, {blocked_pairs} blocked same-parity pairs.')
    print(f'Both alternatives fail for ell={side + 1}, k=5. '
          f'Any valid N({side + 1}, 5) must be at least {len(grid) + 1}.')


if __name__ == '__main__':
    for side in (4, 12, 32):
        audit_grid(side)
    print('For every integer m >= 2 the same argument gives N(m+1, 5) >= m^2+1. '
          'These lower bounds rule out a threshold independent of ell.')
