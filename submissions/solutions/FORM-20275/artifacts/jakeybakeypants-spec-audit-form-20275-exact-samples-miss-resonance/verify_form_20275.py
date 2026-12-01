from fractions import Fraction as Q
from itertools import product


def poly(coeffs, z):
    value = Q(0)
    for coeff in reversed(coeffs):
        value = value * z + coeff
    return value


def step(point, coeffs):
    x, y, z = point
    return 4*x, 2*y + x*poly(coeffs, z), z/2


def linear(point):
    x, y, z = point
    return 4*x, 2*y, z/2


grid = [Q(i, 32) for i in range(-3, 4)]
probe_points = list(product(grid, repeat=3))

# g(z) = z times the product of (1 - z/s) over distinct nonzero probe heights.
g = [Q(0), Q(1)]
for s in sorted({point[2] for point in probe_points} - {Q(0)}):
    updated = g + [Q(0)]
    for j, coeff in enumerate(g):
        updated[j+1] -= coeff/s
    g = updated

assert g[0] == 0 and g[1] == 1
matches = sum(step(point, g) == linear(point) for point in probe_points)
assert matches == len(probe_points)
print(f'Exact identity-conjugacy probe matches: {matches}/{len(probe_points)}')

# S(x,y,z) = (x,y+x*h(z),z) conjugates the probe-matching map to F_z.
# Verify g(z) + 4*h(z/2) = z + 2*h(z) coefficient by coefficient.
h = [Q(0) if j == 1 else coeff/(2-4*Q(1, 2)**j) for j, coeff in enumerate(g)]
for j, coeff in enumerate(g):
    assert coeff + 4*h[j]*Q(1, 2)**j == int(j == 1) + 2*h[j]
print(f'Exact shear identity holds for all {len(g)} polynomial coefficients.')

# Transition orbits for F_z, from near the z-axis to near the x-axis.
X = Z = Q(1, 16)
for n in (4, 8, 16, 32, 64):
    point = (X/4**n, Q(0), Z)
    for _ in range(n):
        point = step(point, [Q(0), Q(1)])
        assert max(map(abs, point)) <= Q(1, 16)
    x, y, z = point
    assert x == X and z == Z/2**n
    assert y == n*X*Z/(2*2**n)
    assert y/z == n*X/2
    print(f'n={n:2d}: endpoint y/z = {y/z}; y/(n*z) = {y/(n*z)}')
