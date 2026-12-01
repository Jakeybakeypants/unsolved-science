from fractions import Fraction as F

I = (F(1), F(0), F(0), F(1))
ZERO = (F(0),) * 4

def add(a, b):
    return tuple(x + y for x, y in zip(a, b))

def scale(s, a):
    return tuple(s * x for x in a)

def mul(a, b):
    return tuple(sum(a[2 * i + k] * b[2 * k + j] for k in range(2))
                 for i in range(2) for j in range(2))

def trace(a):
    return a[0] + a[3]

def projection(x, y):
    return tuple(F(n, x * x + y * y) for n in (x * x, x * y, x * y, y * y))

def spectral(p, x, y):
    return add(scale(x, p), scale(y, add(I, scale(-1, p))))

def product(m, b):
    return mul(mul(m, b), m)

# On these eigenvalues the multiplier x^(1/2 + it), with
# t = pi / log(4), is real and rational. Its value at zero is zero.
root = {F(0): F(0), F(1, 4): F(1, 2), F(1): F(1)}
phase_root = dict(root)
phase_root[F(1, 4)] = F(-1, 2)
effects = {}
for x, y in ((1, 0), (0, 1), (1, 1), (1, -1), (3, 4), (4, -3)):
    p = projection(x, y)
    for u in root:
        for v in root:
            a = spectral(p, u, v)
            m = spectral(p, root[u], root[v])
            n = spectral(p, phase_root[u], phase_root[v])
            assert mul(m, m) == mul(n, n) == a
            assert a not in effects or effects[a] == (m, n)
            effects[a] = (m, n)

checked = other = disagreements = 0
for a, (m, n) in effects.items():
    for b in effects:
        standard, phased = product(m, b), product(n, b)
        assert trace(standard) == trace(phased) == trace(mul(a, b))
        if mul(a, a) == a or mul(a, b) == mul(b, a):
            assert standard == phased
            checked += 1
        else:
            other += 1
            disagreements += standard != phased

p = projection(1, 0)
a = spectral(p, F(1), F(1, 4))
b = projection(1, 1)
assert mul(a, a) != a and mul(a, b) != mul(b, a)
m, n = effects[a]
standard, phased = product(m, b), product(n, b)
observed = tuple(trace(mul(b, c)) for c in (standard, phased))
assert observed == (F(9, 16), F(1, 16))
assert trace(standard) == trace(phased) == F(5, 8)
assert checked > 0 and disagreements > 0
print(f'{len(effects)} distinct effects; {checked} sharp-first or commuting ordered pairs agree exactly')
print(f'{disagreements} of {other} remaining ordered pairs disagree despite exact trace agreement on all {len(effects)**2} pairs')
print(f'Witness: same trace {trace(standard)}, but the same rank-one input state gives {observed[0]} vs {observed[1]} (gap {observed[0] - observed[1]})')
