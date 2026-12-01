from collections import Counter
from itertools import combinations


def cubic_graphs(n):
    g = [set() for _ in range(n)]
    need = [3] * n

    def visit(u):
        if u == n:
            yield g
            return
        degree = need[u]
        options = [v for v in range(u + 1, n) if need[v] > 0]
        need[u] = 0
        for neighbors in combinations(options, degree):
            for v in neighbors:
                need[v] -= 1
                g[u].add(v)
                g[v].add(u)
            yield from visit(u + 1)
            for v in neighbors:
                g[v].remove(u)
                g[u].remove(v)
                need[v] += 1
        need[u] = degree

    yield from visit(0)


def connected(g, skip=None):
    seen = {0}
    todo = [0]
    while todo:
        u = todo.pop()
        for v in g[u]:
            if v not in seen and (u, v) != skip and (v, u) != skip:
                seen.add(v)
                todo.append(v)
    return len(seen) == len(g)


def hamiltonian(g):
    full = (1 << len(g)) - 1

    def visit(u, used):
        if used == full:
            return 0 in g[u]
        return any(visit(v, used | (1 << v)) for v in g[u] if not used & (1 << v))

    return visit(0, 1)


def edges(g):
    return [(u, v) for u in range(len(g)) for v in sorted(g[u]) if u < v]


def pentagons(g):
    def visit(path):
        if len(path) == 5:
            if path[0] in g[path[-1]] and path[1] < path[-1]:
                yield path
            return
        for v in sorted(g[path[-1]]):
            if v > path[0] and v not in path:
                yield from visit(path + (v,))

    for u in range(len(g)):
        yield from visit((u,))


def cycle_edges(path):
    return [tuple(sorted(pair)) for pair in zip(path, path[1:] + path[:1])]


# A bridge in a simple cubic graph leaves an odd number of vertices
# on each side by the degree sum. Each side needs at least five
# vertices: sizes one and three cannot support the required degrees.
# Hence every connected cubic graph on at most eight vertices is bridgeless.
counts = []
for n in (4, 6, 8):
    eligible = passed = 0
    for g in cubic_graphs(n):
        if connected(g):
            eligible += 1
            passed += hamiltonian(g)
    counts.append(eligible)
    print(f'n={n}: exact Hamiltonian checks passed {passed}/{eligible}')
    assert passed == eligible
assert counts == [1, 70, 19320]
print(f'Bounded result: {sum(counts)} exact passes, zero failures')

p = [set() for _ in range(10)]
for i in range(5):
    for u, v in ((i, (i + 1) % 5), (i, i + 5), (i + 5, 5 + (i + 2) % 5)):
        p[u].add(v)
        p[v].add(u)
e = edges(p)
assert len(e) == 15 and all(len(row) == 3 for row in p)
assert connected(p) and all(connected(p, skip=edge) for edge in e)
assert not hamiltonian(p)
print('Petersen, n=10: connected and bridgeless, Hamiltonian=0')

required = Counter({edge: 2 for edge in e})
cover = next((group for group in combinations(pentagons(p), 6)
              if Counter(edge for cycle in group for edge in cycle_edges(cycle)) == required), None)
assert cover is not None
print('Same graph: cycle double cover=1; six simple cycles cover all 15 edges exactly twice')
print('Exact cover witness:', cover)
