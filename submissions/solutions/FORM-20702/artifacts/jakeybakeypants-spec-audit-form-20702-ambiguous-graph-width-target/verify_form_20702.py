from itertools import permutations


# A claw with each of its three edges subdivided once.
vertices = tuple(range(7))
edges = ((0, 1), (0, 2), (0, 3), (1, 4), (2, 5), (3, 6))
adjacency = {vertex: set() for vertex in vertices}
for u, v in edges:
    adjacency[u].add(v)
    adjacency[v].add(u)


def elimination_width(order):
    remaining = {vertex: neighbors.copy() for vertex, neighbors in adjacency.items()}
    width = 0
    for vertex in order:
        neighbors = remaining.pop(vertex)
        width = max(width, len(neighbors))
        for neighbor in neighbors:
            remaining[neighbor].remove(vertex)
            remaining[neighbor].update(neighbors - {neighbor})
    return width


def vertex_separation(order):
    suffix = set(order)
    prefix = set()
    width = 0
    for vertex in order:
        suffix.remove(vertex)
        prefix.add(vertex)
        width = max(width, sum(bool(adjacency[u] & suffix) for u in prefix))
    return width


# Minimizing elimination width gives treewidth. Minimizing vertex separation
# gives pathwidth, with width defined as maximum bag size minus one.
treewidth, pathwidth, count = len(vertices), len(vertices), 0
for order in permutations(vertices):
    count += 1
    treewidth = min(treewidth, elimination_width(order))
    pathwidth = min(pathwidth, vertex_separation(order))

assert (treewidth, pathwidth, count) == (1, 2, 5040)
reported = 1
print(f'Exhaustive exact check over {count} orders on one seven-vertex graph')
print(f'Treewidth = {treewidth}, pathwidth = {pathwidth}')
print(f'Reported value {reported}: treewidth error = {abs(reported - treewidth)}, pathwidth error = {abs(reported - pathwidth)}')
