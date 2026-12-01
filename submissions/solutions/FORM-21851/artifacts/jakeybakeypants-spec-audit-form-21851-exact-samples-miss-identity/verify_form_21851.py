from fractions import Fraction as Q
from itertools import pairwise


def value(points, x):
    for (a, u), (b, v) in pairwise(points):
        if a <= x <= b:
            return u + (v - u) * (x - a) / (b - a)
    raise ValueError('Point outside the domain')


def square_map(points):
    knots = {x for x, y in points}
    for (a, u), (b, v) in pairwise(points):
        if u != v:
            for t, y in points:
                if min(u, v) < t < max(u, v):
                    knots.add(a + (b - a) * (t - u) / (v - u))
    return tuple((x, value(points, value(points, x))) for x in sorted(knots))


def turns(points):
    slopes = [v - u for (a, u), (b, v) in pairwise(points)]
    assert all(slopes)
    return sum(s * t < 0 for s, t in pairwise(slopes))


def max_residual(left, right):
    knots = {x for x, y in left + right}
    return max(abs(value(left, x) - value(right, x)) for x in knots)


half = Q(1, 2)
genuine = ((Q(0), Q(1, 8)), (half, Q(3, 8)), (Q(1), Q(1, 8)))
target = ((Q(0), Q(3, 16)), (half, Q(5, 16)), (Q(1), Q(3, 16)))
assert all(y < half for x, y in target)
assert target[0][1] < target[1][1]
assert turns(target) == turns(square_map(target)) == 1
assert max_residual(square_map(genuine), target) == 0

probes = [Q(i, 1024) for i in range(1025)]
cuts = sorted({half, Q(1)} | {x for x in probes if half < x < 1})
a, b = max(pairwise(cuts), key=lambda pair: pair[1] - pair[0])
m = (a + b) / 2
knots = sorted({Q(0), half, Q(1), a, m, b})
false_root = tuple((x, value(genuine, x) + ((b - a) / 8 if x == m else 0)) for x in knots)
false_square = square_map(false_root)
assert turns(false_root) == turns(false_square) == 1
assert all(y < half for x, y in false_root)
passing = sum(value(false_square, x) == value(target, x) for x in probes)
assert passing == len(probes)
residual = value(false_square, m) - value(target, m)
assert residual == max_residual(false_square, target) == Q(1, 16384)
print(f'Target turning-point counts: F={turns(target)}, F squared={turns(square_map(target))}')
print(f'False root passes {passing}/{len(probes)} exact rational identity checks')
print(f'Off-grid point x={m}: false iterate={value(false_square, m)}, target={value(target, m)}')
print(f'Exact global maximum residual: {residual}; genuine root residual: 0')
