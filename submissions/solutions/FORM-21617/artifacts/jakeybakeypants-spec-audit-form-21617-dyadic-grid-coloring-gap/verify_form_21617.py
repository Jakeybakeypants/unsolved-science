from itertools import combinations, product
from math import isqrt


def color(i, j, q):
    return ((i // q) + (j // q)) % 2


def audit_grid(k):
    q = 1 << k
    n = 4 * q + 1
    # A grid vertex represents the exact point (i/q, j/q).
    # Enumerate every unit displacement, keeping one orientation per edge.
    offsets = []
    for dx in range(-q, q + 1):
        r = q * q - dx * dx
        s = isqrt(r)
        if s * s == r:
            for dy in {s, -s}:
                if dx > 0 or (dx == 0 and dy > 0):
                    offsets.append((dx, dy))
    assert set(offsets) == {(q, 0), (0, q)}
    edges = conflicts = 0
    for dx, dy in offsets:
        for i in range(max(0, -dx), min(n, n - dx)):
            for j in range(max(0, -dy), min(n, n - dy)):
                edges += 1
                conflicts += color(i, j, q) == color(i + dx, j + dy, q)
    assert edges == 2 * n * (n - q) and conflicts == 0
    print(f'dyadic mesh 1/{q}: {n*n} vertices, {edges} exact unit edges, {conflicts} conflicts')


for k in (0, 2, 4, 6):
    audit_grid(k)

# The pair (a, b) denotes (a/2, b*sqrt(3)/2).
triangle = [(0, 0), (2, 0), (1, 1)]
edges = []
for i, j in combinations(range(3), 2):
    a, b = triangle[i]
    c, d = triangle[j]
    if (a - c)**2 + 3 * (b - d)**2 == 4:
        edges.append((i, j))
valid = sum(all(bits[i] != bits[j] for i, j in edges) for bits in product(range(2), repeat=3))
assert len(edges) == 3 and valid == 0
print(f'exact real-plane triangle: {len(edges)} unit edges, {valid}/8 proper two-colorings')
