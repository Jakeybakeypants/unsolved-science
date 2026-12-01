from fractions import Fraction as Q

# Q[C2] in the basis (1, g), with g*g = 1.
def multiply(x, y):
    a, b = x
    c, d = y
    return (a*c + b*d, a*d + b*c)


def characters(x):
    a, b = x
    return (a+b, a-b)


unit = (Q(1), Q(0))
plus = (Q(1, 2), Q(1, 2))
minus = (Q(1, 2), Q(-1, 2))
assert multiply(plus, plus) == plus
assert multiply(minus, minus) == minus
assert multiply(plus, minus) == (0, 0)
assert tuple(a+b for a, b in zip(plus, minus)) == unit
u, v = characters(plus), characters(minus)
det = u[0]*v[1] - u[1]*v[0]
assert det == 1

# For proper assembly, the two irreducibles map to these two projections.
# For free assembly, K_0(BC2) tensor Q has rank 1 by the rational
# K-homology Chern character and finite-group rational homology.
# Its generator from a point maps to the unit by subgroup naturality.
free = characters(unit)
assert free == (1, 1)
assert free[0] - free[1] == 0
assert u[0] - u[1] == 1
print(f'Proper assembly: K_0 matrix columns {tuple(map(int, u))}, {tuple(map(int, v))}; determinant {det}.')
print(f'Free assembly: rational image is the line spanned by {tuple(map(int, free))}; rank 1 in target rank 2.')
print('The character-coordinate difference annihilates the free image but takes value 1 on [plus]; rational cokernel dimension = 1.')