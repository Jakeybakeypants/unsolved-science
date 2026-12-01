from collections import deque
from fractions import Fraction
from itertools import combinations, product


def affine_dimension(points):
    origin = points[0]
    rows = [[Fraction(x - y) for x, y in zip(p, origin)] for p in points[1:]]
    rank = 0
    for col in range(len(origin)):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][col]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(rank + 1, len(rows)):
            factor = rows[i][col] / rows[rank][col]
            rows[i] = [a - factor * b for a, b in zip(rows[i], rows[rank])]
        rank += 1
    return rank


def check_cube(padding):
    # H representation: each of the first three coordinates is in [0,1].
    # All remaining coordinates are fixed by affine equations, not inequalities.
    # The Cartesian product gives the complete vertex list of this box.
    vertices = [bits + (0,) * padding for bits in product((0, 1), repeat=3)]
    ids = set(range(len(vertices)))
    d = affine_dimension(vertices)
    facets = [{i for i, p in enumerate(vertices) if p[j] == b}
              for j in range(3) for b in (0, 1)]
    assert len({frozenset(f) for f in facets}) == 6
    assert all(affine_dimension([vertices[i] for i in f]) == d - 1 for f in facets)
    n = len(facets)
    graph = [set() for _ in vertices]
    for i, j in combinations(range(len(vertices)), 2):
        # The smallest face containing both vertices is the intersection
        # of all facets containing both. It is an edge iff it has two vertices.
        common = [f for f in facets if i in f and j in f]
        if len(ids.intersection(*common)) == 2:
            graph[i].add(j)
            graph[j].add(i)
    diameter = 0
    for source in ids:
        distance = {source: 0}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        assert len(distance) == len(ids)
        diameter = max(diameter, max(distance.values()))
    ambient = len(vertices[0])
    correct_bound = n - d
    ambient_bound = n - ambient
    assert (d, n, diameter) == (3, 6, 3)
    assert diameter - correct_bound == 0
    assert diameter - ambient_bound == padding
    print(f'ambient={ambient}, affine={d}, facets={n}, diameter={diameter}')
    print(f'  affine bound={correct_bound}, violation={diameter > correct_bound}; '
          f'ambient bound={ambient_bound}, violation={diameter > ambient_bound}, '
          f'false excess={diameter - ambient_bound}')


if __name__ == '__main__':
    check_cube(0)
    check_cube(1)
    check_cube(2)
