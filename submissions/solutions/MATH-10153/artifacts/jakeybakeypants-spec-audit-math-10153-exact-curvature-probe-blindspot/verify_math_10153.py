from fractions import Fraction as F
from itertools import combinations


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def wedge(u, v, i, j):
    return u[i] * v[j] - u[j] * v[i]


def product_curvature(u, v):
    area_squared = dot(u, u) * dot(v, v) - dot(u, v) ** 2
    assert area_squared > 0
    return wedge(u, v, 0, 1) ** 2 / area_squared


# In adapted coordinates, directions 0 and 1 span the tangent plane of
# the unit sphere; directions 2 and 3 are tangent to the flat torus.
axes = [tuple(F(i == j) for i in range(4)) for j in range(4)]
rows = [(5, 5, 5, 5), (-7, -1, 1, 7), (5, -5, -5, 5), (1, -7, 7, -1)]
frame = [tuple(F(x, 10) for x in col) for col in zip(*rows)]
assert all(dot(u, v) == (i == j) for i, u in enumerate(frame) for j, v in enumerate(frame))
pairs = list(combinations(range(4), 2))
samples = [product_curvature(frame[i], frame[j]) for i, j in pairs]
assert min(samples) == F(1, 100) and max(samples) == F(49, 100)


def positive_comparison(coords):
    # A diagonal algebraic curvature operator in the probe wedge basis.
    # Each diagonal term is the square of a simple two-form, so Bianchi holds.
    return sum(value * coord ** 2 for value, coord in zip(samples, coords))


unit_probes = [tuple(F(i == j) for i in range(6)) for j in range(6)]
assert [positive_comparison(w) for w in unit_probes] == samples
mixed = (axes[0], axes[2])
mixed_coords = [wedge(tuple(dot(u, b) for b in frame), tuple(dot(v, b) for b in frame), i, j) for u, v in [mixed] for i, j in pairs]
assert dot(mixed_coords, mixed_coords) == 1
assert product_curvature(*mixed) == 0
assert positive_comparison(mixed_coords) >= min(samples)

sphere_cells, torus_cells = (1, 0, 1), (1, 2, 1)
cells = [0] * 5
for i, a in enumerate(sphere_cells):
    for j, b in enumerate(torus_cells):
        cells[i + j] += a * b
chi = sum((-1) ** k * count for k, count in enumerate(cells))
assert chi == 0

print('Exact sectional curvatures on the six orthonormal-frame planes:', ', '.join(map(str, samples)))
print('Both tensors have identical probe values; smallest probe:', min(samples))
print('Exact global minimum for the product metric: 0 (square numerator, attained on a mixed plane)')
print('Strictly positive comparison tensor on that same unit plane:', positive_comparison(mixed_coords))
print('Euler characteristic of S^2 x T^2:', chi)
print('The probe rule would admit a spurious counterexample to positive sectional curvature implying positive Euler characteristic.')
