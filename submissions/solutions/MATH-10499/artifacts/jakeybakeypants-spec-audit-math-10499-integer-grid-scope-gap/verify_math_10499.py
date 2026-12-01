from itertools import combinations
from math import isqrt


def count_edges(points, is_unit):
    return sum(is_unit(x - u, y - v) for (x, y), (u, v) in combinations(points, 2))


def main():
    side = 4
    points = [(a, b) for a in range(side) for b in range(side)]
    n = len(points)

    # Integer coordinates: each occupied row or column contributes at most its size minus one.
    # With r occupied rows and c occupied columns, r*c >= n and E <= 2*n-r-c.
    min_row_col_sum = min(r + (n + r - 1) // r for r in range(1, n + 1))
    assert min_row_col_sum == 2 * isqrt(n) == 8
    integer_upper = 2 * n - min_row_col_sum
    square_edges = count_edges(points, lambda a, b: a*a + b*b == 1)

    # Interpret coefficients (a,b) as (a+b/2, b*sqrt(3)/2).
    # The squared distance is exactly a*a+a*b+b*b for coefficient differences.
    triangular_edges = count_edges(points, lambda a, b: a*a + a*b + b*b == 1)
    assert square_edges == integer_upper == 24
    assert triangular_edges == 33 > 2 * n > integer_upper
    print(f'n={n}: exact maximum over integer-coordinate sets = {integer_upper}, attained by the square patch')
    print(f'n={n}: exact unit-distance count in an algebraic-coordinate planar set = {triangular_edges}')
    print(f'Restricting the coordinate domain changes the extremal answer by at least {triangular_edges - integer_upper} edges, or 37.5% of the integer maximum')


if __name__ == '__main__':
    main()
