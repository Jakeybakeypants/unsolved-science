from fractions import Fraction
from math import comb, isqrt


def exact_rank(rows):
    matrix = [[Fraction(value) for value in row] for row in rows]
    rank = 0
    for column in range(len(matrix[0])):
        pivot = next((row for row in range(rank, len(matrix)) if matrix[row][column]), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        for row in range(rank + 1, len(matrix)):
            factor = matrix[row][column] / matrix[rank][column]
            if factor:
                matrix[row] = [a - factor * b for a, b in zip(matrix[row], matrix[rank])]
        rank += 1
        if rank == len(matrix):
            break
    return rank


def multiply_by_linear(coefficients, root):
    result = [0] * (len(coefficients) + 1)
    for power, coefficient in enumerate(coefficients):
        result[power] -= root * coefficient
        result[power + 1] += coefficient
    return result


def vanishing_order(coefficients, x):
    for order in range(len(coefficients)):
        coefficient = sum(coefficients[k] * comb(k, order) * x ** (k - order)
                          for k in range(order, len(coefficients)))
        if coefficient:
            return order
    raise AssertionError('Expected a nonzero polynomial')


points = [(x, y) for x in range(4) for y in range(4)]
r = len(points)
monomials = [(i, j) for i in range(4) for j in range(4 - i)]
rank = exact_rank([[x ** i * y ** j for i, j in monomials] for x, y in points])
assert r == 16 and len(set(points)) == r and rank == len(monomials) == 10
print(f'Degree <= 3 evaluation rank on {r} distinct grid points: {rank}/{len(monomials)}.')
for m in (1, 2, 3):
    coefficients = [1]
    for root in range(4):
        for _ in range(m):
            coefficients = multiply_by_linear(coefficients, root)
    degree = len(coefficients) - 1
    assert coefficients[-1] == 1
    orders = [vanishing_order(coefficients, x) for x, _ in points]
    assert orders == [m] * r
    gap = degree * degree - r * m * m
    strict_lower_bound = isqrt(r * m * m) + 1
    assert gap == 0 and degree < strict_lower_bound
    print(f'm={m}: degree={degree}, multiplicity={min(orders)} at all {r} points, '
          f'd^2 - r*m^2={gap}, weak bound passes={gap >= 0}, '
          f'strict bound passes={gap > 0}, strict integer lower bound={strict_lower_bound}.')
print('At m=1 the exact grid minimum is 4. The strict very-general bound requires degree at least 5.')
