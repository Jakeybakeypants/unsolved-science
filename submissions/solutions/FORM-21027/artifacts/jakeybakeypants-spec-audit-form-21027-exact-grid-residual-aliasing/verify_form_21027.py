from fractions import Fraction
from math import comb


def dy(poly, n):
    # Monomial keys are powers of S = sin(n*y) and C = cos(n*y).
    out = {}
    for (s, c), a in poly.items():
        if s:
            key = (s - 1, c + 1)
            out[key] = out.get(key, 0) + n * s * a
        if c:
            key = (s + 1, c - 1)
            out[key] = out.get(key, 0) - n * c * a
    return out


def at(poly, s, c):
    return sum(a * s**i * c**j for (i, j), a in poly.items())


def mean_sin_power(k):
    return Fraction(comb(k, k // 2), 2**k) if k % 2 == 0 else Fraction(0)


def mean_monomial(s, c):
    if s % 2 or c % 2:
        return Fraction(0)
    return sum((-1)**j * comb(c // 2, j) * mean_sin_power(s + 2*j)
               for j in range(c // 2 + 1))


def mean_square(poly):
    return sum(a*b*mean_monomial(i+k, j+l)
               for (i, j), a in poly.items()
               for (k, l), b in poly.items())


# On the periodic cube of side 2*pi, compare the zero solution with
# the steady shear u = (w(y), 0, 0). Use p = f = 0 and nu = alpha = 1.
# Both divergence and convection vanish identically. The first
# momentum residual is therefore w - w_yy.
for n, amplitude in ((8, 1), (32, 10), (128, 100)):
    w = {(3, 0): amplitude}
    wy = dy(w, n)
    wyy = dy(wy, n)
    residual = dict(w)
    for key, a in wyy.items():
        residual[key] = residual.get(key, 0) - a

    # At every grid node y = 2*pi*j/n the phase is an integer turn.
    phases = [Fraction(n*j, n) % 1 for j in range(n)]
    assert set(phases) == {Fraction(0)}
    nodal = tuple(at(poly, 0, 1) for poly in (w, wy, wyy, residual))
    assert nodal == (0, 0, 0, 0)

    # At y = pi/(2*n), the phase is a quarter turn.
    off_grid = at(residual, 1, 0)
    assert off_grid == amplitude * (1 + 3*n*n)
    energy = mean_square(w) / 2
    dissipation = mean_square(wy) + mean_square(w)
    assert energy == Fraction(5*amplitude**2, 32)
    assert dissipation == Fraction(amplitude**2 * (9*n*n + 5), 16)
    print(f'n={n}, amplitude={amplitude}: all {n**3} grid nodes match the zero solution')
    print(f'  exact nodal (w, w_y, w_yy, residual) = {nodal}')
    print(f'  exact off-grid residual = {off_grid}')
    print(f'  mean kinetic energy = {energy}; unforced steady energy-balance defect = {dissipation}')
