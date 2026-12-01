from collections import Counter, defaultdict
from itertools import combinations_with_replacement
from math import factorial


def moments(n):
    quadratic = defaultdict(int)
    cubic = defaultdict(int)
    for xs in combinations_with_replacement(range(1, n + 1), 6):
        weight = factorial(6)
        for multiplicity in Counter(xs).values():
            weight //= factorial(multiplicity)
        linear = sum(xs)
        square = sum(x * x for x in xs)
        cube = sum(x ** 3 for x in xs)
        quadratic[linear, square] += weight
        cubic[linear, square, cube] += weight
    assert sum(quadratic.values()) == sum(cubic.values()) == n ** 6
    return sum(v * v for v in quadratic.values()), sum(v * v for v in cubic.values())


rows = [(n, *moments(n)) for n in range(1, 13)]
assert all(q == j for n, q, j in rows if n <= 3)
n, q, j = rows[3]
assert q > j
print(f'Exact quadratic and cubic counts agree at X=1,2,3; at X={n}: {q} versus {j}')
a = (1, 1, 1, 3, 3, 3)
b = (1, 1, 2, 2, 2, 4)
pa = tuple(sum(x ** k for x in a) for k in (1, 2, 3))
pb = tuple(sum(x ** k for x in b) for k in (1, 2, 3))
assert pa[:2] == pb[:2] and pa[2] != pb[2]
print(f'Explicit pair counted only by the quadratic observable: {pa} versus {pb}')

# Fit an integer constant to exact quadratic counts at epsilon=1.
c = max((q + n ** 7 - 1) // n ** 7 for n, q, j in rows)
assert all(q <= c * n ** 7 and j <= c * n ** 7 for n, q, j in rows)
# There are at most 36*X**3 linear and square sum bins for X**6 tuples.
# Cauchy-Schwarz gives Q(X) >= X**9/36.
x = 6 * c + 1
lower = (x ** 9 + 35) // 36
assert lower > c * x ** 7
print(f'Both observables pass all 12 exact checks with C={c} at exponent 7')
print(f'At X={x}, the quadratic count is at least {lower}, above the certified bound {c * x ** 7}')
print('The quadratic count has no global exponent-7 constant: Q(X)/X**7 >= X**2/36')

# Even the correct cubic observable does not make a finite window a proof.
d = max((j + n ** 5 - 1) // n ** 5 for n, q, j in rows)
assert all(j <= d * n ** 5 for n, q, j in rows)
y = d + 1
assert y ** 6 > d * y ** 5
print(f'The correct cubic counts also pass the false exponent-5 bound at all 12 inputs with D={d}')
print(f'At X={y}, ordered diagonal pairs alone give {y ** 6}, above {d * y ** 5}')
