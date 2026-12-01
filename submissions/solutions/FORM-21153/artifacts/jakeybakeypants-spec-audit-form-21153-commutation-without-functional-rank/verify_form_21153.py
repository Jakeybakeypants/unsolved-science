from itertools import combinations


def add(a, b, sign=1):
    out = a.copy()
    for monomial, coefficient in b.items():
        out[monomial] = out.get(monomial, 0) + sign * coefficient
    return {m: c for m, c in out.items() if c}


def mul(a, b):
    out = {}
    for m, c in a.items():
        for n, d in b.items():
            key = tuple(i + j for i, j in zip(m, n))
            out[key] = out.get(key, 0) + c * d
    return {m: c for m, c in out.items() if c}


def diff(a, axis):
    out = {}
    for m, c in a.items():
        if m[axis]:
            key = list(m)
            key[axis] -= 1
            out[tuple(key)] = c * m[axis]
    return out


def minor(a, b, i, j):
    return add(mul(diff(a, i), diff(b, j)), mul(diff(a, j), diff(b, i)), -1)


def audit(h, f):
    bracket = add(minor(h, f, 0, 2), minor(h, f, 1, 3))
    nonzero_minors = sum(bool(minor(h, f, i, j)) for i, j in combinations(range(4), 2))
    return len(bracket), nonzero_minors


def main():
    # Canonical coordinate order: q1, q2, p1, p2.
    h = {(2, 0, 0, 0): 1, (0, 2, 0, 0): 1, (0, 0, 2, 0): 1, (0, 0, 0, 2): 1}
    dependent = mul(h, h)
    independent = {(2, 0, 0, 0): 1, (0, 0, 2, 0): 1}
    assert dependent and dependent != h and dependent != independent
    bad = audit(h, dependent)
    good = audit(h, independent)
    assert bad == (0, 0)
    assert good == (0, 4)
    for name, (bracket_terms, minors) in [('H squared', bad), ('first oscillator energy', good)]:
        print(f'{name}: exact bracket has {bracket_terms} nonzero coefficients; {minors}/6 Jacobian minors are nonzero polynomials')
    print('Both pass exact commutation. Only the second supplies an independent integral.')


if __name__ == '__main__':
    main()
