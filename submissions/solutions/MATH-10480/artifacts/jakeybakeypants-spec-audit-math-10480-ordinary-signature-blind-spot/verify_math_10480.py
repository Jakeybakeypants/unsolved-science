from fractions import Fraction
from itertools import permutations
from math import comb


def det(matrix):
    n = len(matrix)
    result = 0
    for perm in permutations(range(n)):
        inversions = sum(perm[i] > perm[j] for i in range(n) for j in range(i + 1, n))
        term = (-1) ** inversions
        for i in range(n):
            term *= matrix[i][perm[i]]
        result += term
    return result


# M = CP^2 x T^4 with the product orientation.
# Its Pontryagin class is (1 + x^2)^3 in the ring with x^3 = 0.
# The torus tangent bundle is trivial. The list indexes powers of x.
p = [1, 0, comb(3, 1)]
p1_squared = sum(p[i] * p[4 - i] for i in range(2, 3)) if len(p) > 4 else 0
p2 = p[4] if len(p) > 4 else 0
ordinary_signature = Fraction(7 * p2 - p1_squared, 45)
l1_coefficient = Fraction(p[2], 3)

# Each matrix postcomposes the projection to BZ^4 = T^4.
# The pullback of a fixed top cohomology generator scales by its determinant.
identity = [[int(i == j) for j in range(4)] for i in range(4)]
reflection = [row.copy() for row in identity]
reflection[0][0] = -1
assert abs(det(identity)) == abs(det(reflection)) == 1

# The product orientation pairs x^2 times the torus generator to +1.
ordinary = (ordinary_signature, ordinary_signature)
higher = tuple(l1_coefficient * det(a) for a in (identity, reflection))
assert ordinary == (0, 0)
assert higher == (1, -1)
print(f'Exact ordinary signatures: {ordinary[0]} and {ordinary[1]}; gap = {abs(ordinary[0] - ordinary[1])}')
print(f'Exact degree-four higher signatures: {higher[0]} and {higher[1]}; gap = {abs(higher[0] - higher[1])}')
print('Both maps classify the universal cover, but the identity on M does not intertwine their markings.')
print('Exact agreement at the unit class neither tests all higher signatures nor validates map compatibility.')
