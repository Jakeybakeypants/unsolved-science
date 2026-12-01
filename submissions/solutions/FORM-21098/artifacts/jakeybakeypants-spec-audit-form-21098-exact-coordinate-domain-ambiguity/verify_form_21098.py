from fractions import Fraction as F
from itertools import combinations, product


def sub(x, y):
    return x[0] - y[0], x[1] - y[1]


def square(x):
    a, b = x
    return a * a + 3 * b * b, 2 * a * b


def distance_squared(p, q):
    x = square(sub(p[0], q[0]))
    y = square(sub(p[1], q[1]))
    return x[0] + y[0], x[1] + y[1]


def grid_distance_squared(p, q):
    return sum((a - b) ** 2 for a, b in zip(p, q))


def main():
    grid = list(product(range(-2, 3), repeat=2))
    histogram = [0, 0, 0, 0]
    for triple in combinations(grid, 3):
        edges = sum(grid_distance_squared(p, q) == 1 for p, q in combinations(triple, 2))
        histogram[edges] += 1
    assert sum(histogram) == 2300 and histogram[3] == 0 and histogram[2] > 0

    # The pair (a, b) represents a + b sqrt(3).
    z = (F(0), F(0))
    one = (F(1), F(0))
    half = (F(1, 2), F(0))
    root_half = (F(0), F(1, 2))
    rational = ((z, z), (one, z), (z, one))
    algebraic = ((z, z), (one, z), (half, root_half))
    rat_d2 = [distance_squared(p, q) for p, q in combinations(rational, 2)]
    alg_d2 = [distance_squared(p, q) for p, q in combinations(algebraic, 2)]
    assert rat_d2 == [one, one, (F(2), F(0))]
    assert alg_d2 == [one, one, one]

    # A rational unit triangle would have det(u,v)^2 = 3/4:
    # u and v have norm 1 and inner product 1/2 by polarization.
    gram = F(1) - F(1, 2) ** 2
    assert gram == F(3, 4)
    # Writing 2 det(u,v) = a/b in lowest terms would give a^2 = 3b^2.
    # Modulo 3 forces a divisible by 3, then b divisible by 3, a contradiction.
    assert [r for r in range(3) if r * r % 3 == 0] == [0]

    print('5 by 5 integer grid: counts for 0, 1, 2, 3 unit edges:', histogram)
    print('Rational upper bound: a third edge forces determinant squared', gram)
    print('Rational witness squared distances:', [str(a) for a, b in rat_d2])
    print('Algebraic witness squared distances:', [str(a) for a, b in alg_d2])
    print('Exact maximum unit edges on three distinct points: rational = 2; real algebraic = 3')


if __name__ == '__main__':
    main()
