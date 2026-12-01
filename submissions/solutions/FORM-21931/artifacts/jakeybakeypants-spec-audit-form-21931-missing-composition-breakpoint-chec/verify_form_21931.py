from fractions import Fraction as Q


def spline(pairs):
    return tuple((Q(x), Q(y)) for x, y in pairs)


def value(p, x):
    for (a, u), (b, v) in zip(p, p[1:]):
        if a <= x <= b:
            return u + (v - u) * (x - a) / (b - a)
    raise ValueError('point outside spline domain')


def knots(p):
    return {x for x, _ in p}


def compose(outer, inner):
    pts = knots(inner)
    for (a, u), (b, v) in zip(inner, inner[1:]):
        for k in knots(outer):
            if min(u, v) < k < max(u, v):
                pts.add(a + (b - a) * (k - u) / (v - u))
    return tuple((x, value(outer, value(inner, x))) for x in sorted(pts))


def turns(p):
    ys = [y for _, y in p]
    return {p[i][0] for i in range(1, len(p) - 1)
            if (ys[i] - ys[i - 1]) * (ys[i + 1] - ys[i]) < 0}


f = spline([(0, '11/16'), ('1/2', 1), ('3/4', '29/32'),
            ('7/9', '7/8'), ('5/6', '11/16'), (1, '1/2')])
g = spline([(0, '3/4'), ('1/2', 1), ('3/4', '7/8'), (1, '1/2')])
f2 = compose(f, f)
g2 = compose(g, g)
g3 = compose(g, g2)
k = Q(1, 2)
assert turns(f) == turns(f2) == {k}
assert min(y for _, y in f) == k and max(y for _, y in f) == 1
for p in (f, g):
    right = [y for x, y in p if x >= k]
    assert all(u > v for u, v in zip(right, right[1:]))

supplied = knots(f) | knots(g)
full = supplied | knots(g3)

def residual(x):
    return value(g3, x) - value(f, x)


listed_error = max(abs(residual(x)) for x in supplied)
global_error = max(abs(residual(x)) for x in full)
witness = Q(1, 6)
assert len(supplied) == 6 and listed_error == 0
assert witness in full - supplied
assert value(g3, witness) == Q(7, 8)
assert value(f, witness) == Q(19, 24)
assert residual(witness) == global_error == Q(1, 12)
print('F and F squared have the same sole turning point:', k)
print('F maps onto [1/2, 1]; F and G both decrease on that interval')
print(f'Exact check of all {len(supplied)} supplied knots: max residual = {listed_error}')
print(f'At composition knot x={witness}: G cubed={value(g3, witness)}, F={value(f, witness)}')
print(f'Exact full-interval maximum absolute residual: {global_error}')
