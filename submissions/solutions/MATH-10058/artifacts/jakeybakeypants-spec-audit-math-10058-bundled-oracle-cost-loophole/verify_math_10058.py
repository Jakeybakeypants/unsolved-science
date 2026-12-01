from fractions import Fraction


def add(p, q, sign=1):
    out = [0] * max(len(p), len(q))
    for i, v in enumerate(p):
        out[i] += v
    for i, v in enumerate(q):
        out[i] += sign * v
    return out


def mul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, u in enumerate(p):
        for j, v in enumerate(q):
            out[i + j] += u * v
    return out


def value(p, x):
    return sum(v * x**i for i, v in enumerate(p))


def step(x, bundled):
    calls = []

    def query(*orders):
        calls.append(orders)
        return tuple(value(polys[k], x) for k in orders)

    (f,) = query(0)
    if bundled:
        d, dd = query(1, 2)
    else:
        (d,) = query(1)
        (dd,) = query(2)
    return x - 2 * f * d / (2 * d * d - f * dd), len(calls)


polys = ([0, 1, 0, 1], [1, 0, 3], [0, 6])
f, d, dd = polys
den = add(mul([2], mul(d, d)), mul(f, dd), -1)
num = add(mul([0, 1], den), mul([2], mul(f, d)), -1)
assert den == [2, 0, 6, 0, 12]
assert num == [0, 0, 0, -2, 0, 6]
first = next(i for i, v in enumerate(num) if v)
lead = Fraction(num[first], den[0])
assert first == 3 and lead == -1
print(f'Exact local order: {first}; limit of next error / error cubed: {lead}')
for bundled in (False, True):
    label = 'bundled derivatives' if bundled else 'scalar evaluations'
    for k in (8, 32, 128):
        x = Fraction(1, k)
        y, n = step(x, bundled)
        assert y == value(num, x) / value(den, x)
    bound = 2**(n - 1)
    print(f'{label}: n={n}, conjectured bound={bound}, order={first}, apparent violation={first > bound}')
    assert (first > bound) == bundled
