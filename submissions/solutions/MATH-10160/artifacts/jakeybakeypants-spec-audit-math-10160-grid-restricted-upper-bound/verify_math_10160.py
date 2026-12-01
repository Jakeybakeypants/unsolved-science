from fractions import Fraction
from itertools import combinations, product


def minimum_area(points, scale):
    return min(
        Fraction(abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)), 2 * scale**2)
        for (ax, ay), (bx, by), (cx, cy) in combinations(points, 3)
    )


def main():
    grid = tuple(product(range(3), repeat=2))
    grid_areas = [minimum_area(points, 2) for points in combinations(grid, 5)]
    grid_optimum = max(grid_areas)
    witness = ((0, 0), (6, 0), (6, 4), (3, 6), (0, 4))
    assert len(witness) == len(set(witness)) == 5
    assert all(0 <= coordinate <= 6 for point in witness for coordinate in point)
    witness_area = minimum_area(witness, 6)
    assert len(grid_areas) == 126
    assert grid_optimum == Fraction(1, 8)
    assert witness_area == Fraction(1, 6)
    assert witness_area - grid_optimum == Fraction(1, 24)
    print(f'Five-point subsets exhaustively checked: {len(grid_areas)}')
    print(f'Exact maximum minimum triangle area on the 3x3 grid: {grid_optimum}')
    print(f'Exact minimum triangle area of a feasible unit-square configuration: {witness_area}')
    print(f'The feasible configuration exceeds the proposed upper bound by {witness_area - grid_optimum}.')


if __name__ == '__main__':
    main()
