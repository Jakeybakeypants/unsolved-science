from fractions import Fraction as F
from itertools import product

STAR = ((0, 3, F(1)), (1, 3, F(1)), (2, 3, F(1)))
TRIANGLE = ((0, 1, F(1, 3)), (0, 2, F(1, 3)), (1, 2, F(1, 3)))


def boundary_flux(edges, boundary):
    pressure = dict(enumerate(map(F, boundary)))
    vertices = {v for a, b, _ in edges for v in (a, b)}
    internal = vertices - pressure.keys()
    assert len(internal) <= 1
    for node in internal:
        neighbors = [(b if a == node else a, g) for a, b, g in edges if node in (a, b)]
        pressure[node] = sum(g * pressure[v] for v, g in neighbors) / sum(g for _, g in neighbors)
    net = dict.fromkeys(vertices, F(0))
    for a, b, g in edges:
        flow = g * (pressure[a] - pressure[b])
        net[a] += flow
        net[b] -= flow
    assert all(net[v] == 0 for v in internal)
    return tuple(net[v] for v in range(3))


def cycle_rank(edges):
    vertices = {v for a, b, _ in edges for v in (a, b)}
    seen = {0}
    for _ in vertices:
        for a, b, _ in edges:
            if a in seen or b in seen:
                seen.update((a, b))
    assert seen == vertices
    return len(edges) - len(vertices) + 1


basis = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
star_columns = tuple(boundary_flux(STAR, p) for p in basis)
triangle_columns = tuple(boundary_flux(TRIANGLE, p) for p in basis)
assert star_columns == triangle_columns
print('Exact shared boundary-response columns:', [tuple(map(str, c)) for c in star_columns])

pressures = list(product(range(-2, 3), repeat=3))
reference = [boundary_flux(STAR, p) for p in pressures]
challenger = [boundary_flux(TRIANGLE, p) for p in pressures]
challenger_sse = sum((a - b) ** 2 for ref, pred in zip(reference, challenger) for a, b in zip(ref, pred))
baseline_sse = sum(a ** 2 for ref in reference for a in ref)
assert challenger_sse == 0 and baseline_sse == 500
assert cycle_rank(STAR) == 0 and cycle_rank(TRIANGLE) == 1
print(f'Illustrative terminal-flux benchmark: {len(pressures)} pressure settings; zero-predictor SSE={baseline_sse}; triangle SSE={challenger_sse}')
print(f'Hidden anatomy differs: reference cycle rank={cycle_rank(STAR)}; challenger cycle rank={cycle_rank(TRIANGLE)}')
print('Basis responses agree exactly, so no additional pressure settings can distinguish these linear models.')