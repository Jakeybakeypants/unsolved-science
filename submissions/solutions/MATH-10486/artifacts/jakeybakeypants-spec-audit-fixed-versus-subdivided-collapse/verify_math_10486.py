from itertools import combinations


def free_pairs(state, dim, below, regular):
    for face in sorted(state & regular):
        cofaces = [cell for cell in state if below(face, cell)]
        if len(cofaces) == 1:
            cell = cofaces[0]
            if cell in regular and dim[cell] == dim[face] + 1:
                yield face, cell


def reachable(start, dim, below, regular):
    seen = {start}
    todo = [start]
    while todo:
        state = todo.pop()
        for face, cell in free_pairs(state, dim, below, regular):
            nxt = state - {face, cell}
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return seen


# One closed disk: v is one point of its boundary, e is the rest
# of the boundary, and f is its interior. The characteristic interval
# for e identifies its two endpoints. The characteristic disk for f
# is embedded. Take the product with the two endpoints and open edge
# of the interval, keeping the original characteristic maps.
dim = {(a, b): a + int(b == 2) for a in range(3) for b in range(3)}
original = frozenset(dim)
regular = frozenset((a, b) for a, b in original if a != 1)


def product_below(x, y):
    a, b = x
    c, d = y
    return x != y and a <= c and (b == d or d == 2)


states = reachable(original, dim, product_below, regular)
minimum = min(map(len, states))
assert len(original) == 9 and len(states) == 3 and minimum == 7
print(f'Fixed CW product: {len(original)} cells, {len(states)} reachable states, minimum {minimum} cells; no collapse to a point under the regular-pair rule.')

# Realize the same disk as a triangle, with v at one corner. The
# staircase tetrahedra triangulate its prism and refine the nine cells.
tetrahedra = (
    ((0, 0), (1, 0), (2, 0), (2, 1)),
    ((0, 0), (1, 0), (1, 1), (2, 1)),
    ((0, 0), (0, 1), (1, 1), (2, 1)),
)
triangulated = frozenset(face for tet in tetrahedra for size in range(1, 5) for face in combinations(tet, size))
simplex_dim = {face: len(face) - 1 for face in triangulated}
vertices = {face: frozenset(face) for face in triangulated}


def simplex_below(x, y):
    return vertices[x] < vertices[y]


def find_collapse(state, dead):
    if len(state) == 1:
        return [] if simplex_dim[next(iter(state))] == 0 else None
    if state in dead:
        return None
    for face, cell in free_pairs(state, simplex_dim, simplex_below, triangulated):
        tail = find_collapse(state - {face, cell}, dead)
        if tail is not None:
            return [(face, cell)] + tail
    dead.add(state)
    return None


path = find_collapse(triangulated, set())
assert path is not None and len(triangulated) == 31 and len(path) == 15
state = triangulated
for pair in path:
    assert pair in set(free_pairs(state, simplex_dim, simplex_below, triangulated))
    state = state - set(pair)
assert len(state) == 1 and simplex_dim[next(iter(state))] == 0
print(f'Triangulation of the same product: {len(triangulated)} simplices, {len(path)} checked free-face moves, {len(state)} vertex remaining.')
