from math import comb


def add(*polys):
    out = {}
    for p in polys:
        for term, c in p.items():
            out[term] = out.get(term, 0) + c
    return {term: c for term, c in out.items() if c}


def scale(p, s):
    return {term: s * c for term, c in p.items() if s * c}


def multiply(p, q):
    out = {}
    for (i, j), a in p.items():
        for (k, l), b in q.items():
            term = (i + k, j + l)
            out[term] = out.get(term, 0) + a * b
    return {term: c for term, c in out.items() if c}


def derivative(p, axis):
    if axis == 0:
        return {(i - 1, j): i * c for (i, j), c in p.items() if i}
    return {(i, j - 1): j * c for (i, j), c in p.items() if j}


def laplacian(p):
    return add(*(derivative(derivative(p, a), a) for a in (0, 1)))


def value(p, x, y):
    return sum(c * x**i * y**j for (i, j), c in p.items())


def edge(p, axis, sign):
    out = {}
    for powers, c in p.items():
        k = powers[1 - axis]
        out[k] = out.get(k, 0) + c * sign**powers[axis]
    return {k: c for k, c in out.items() if c}


b = multiply({(2, 0): 1, (0, 0): -1}, {(0, 2): 1, (0, 0): -1})
cases = 65
for n in range(cases):
    u = {(n - j, j): (-1)**(j // 2) * comb(n, j) for j in range(0, n + 1, 2)}
    g = add(u, multiply(b, {(n, 0): 1}))
    assert laplacian(g)
    assert not laplacian(u)
    for axis in (0, 1):
        for sign in (-1, 1):
            assert not edge(add(u, scale(g, -1)), axis, sign)

# Exact agreement along every edge forces u - g to be a multiple of b:
# each of the four distinct linear edge factors divides the difference.
# The product rule then makes the Laplacian of that difference zero at
# each corner for every polynomial quotient, with no degree restriction.
corners = [(x, y) for x in (-1, 1) for y in (-1, 1)]
for x, y in corners:
    assert all(value(p, x, y) == 0 for p in (b, derivative(b, 0), derivative(b, 1), laplacian(b)))
g_bad = {(2, 0): 1}
obstruction = [value(laplacian(g_bad), x, y) for x, y in corners]
assert obstruction == [2, 2, 2, 2]

# On the unit disk the same datum does admit a polynomial solution.
# Work with twice the solution so all arithmetic remains integral.
u_twice = {(0, 0): 1, (2, 0): 1, (0, 2): -1}
assert not laplacian(u_twice)
assert add(u_twice, scale(g_bad, -2)) == {(0, 0): 1, (2, 0): -1, (0, 2): -1}

print(f'Square: {cases}/{cases} exact polynomial Dirichlet certificates; zero PDE and whole-edge residuals.')
print(f'Square, datum x^2: unavoidable corner Laplacian values {obstruction}; harmonicity requires all zeros.')
print('Unit disk, datum x^2: exact polynomial certificate exists.')
