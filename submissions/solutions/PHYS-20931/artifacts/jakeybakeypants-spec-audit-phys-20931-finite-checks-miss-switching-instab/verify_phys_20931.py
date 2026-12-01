from fractions import Fraction
from itertools import product


def mul(a, b):
    p, q, r, s = a
    t, u, v, w = b
    return (p*t + q*v, p*u + q*w, r*t + s*v, r*u + s*w)


def spectral_radius(word, matrices, scale):
    m = (1, 0, 0, 1)
    for symbol in word:
        m = mul(matrices[symbol], m)
    p, q, r, s = m
    if 1 in word:
        assert p*s == q*r
        numerator = abs(p + s)
    else:
        assert r == 0 and p == s
        numerator = abs(p)
    return Fraction(numerator, scale ** len(word))


horizon = 10
scale = 4 * horizon
matrices = ((scale - 1, scale - 1, 0, scale - 1), (0, 0, 4, 0))
checked = 0
maximum = Fraction(0)
for length in range(1, horizon + 1):
    for word in product((0, 1), repeat=length):
        radius = spectral_radius(word, matrices, scale)
        assert radius < 1
        maximum = max(maximum, radius)
        checked += 1

witness = (1,) + (0,) * (2 * horizon)
growth = spectral_radius(witness, matrices, scale)
assert growth == 2 * Fraction(scale - 1, scale) ** (2 * horizon)
assert growth > Fraction(6, 5)
print(f'Exact finite test: {checked} of {checked} products have spectral radius below 1.')
print(f'Maximum tested spectral radius: {maximum}.')
print(f'Untested period {len(witness)}: exact spectral radius {growth}, greater than 6/5.')
print('Repeating this period gives exponential growth along its unstable eigenvector.')
