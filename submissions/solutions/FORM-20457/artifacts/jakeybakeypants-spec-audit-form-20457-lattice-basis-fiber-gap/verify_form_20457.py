from itertools import combinations, permutations, product

I = range(3)
cells = list(product(I, repeat=3))
index = {cell: i for i, cell in enumerate(cells)}
lines = [[index[c] for c in cells if c[a] == u and c[b] == v]
         for a, b in combinations(I, 2) for u, v in product(I, repeat=2)]


def margins(t):
    return tuple(sum(t[i] for i in line) for line in lines)


def cube(pairs):
    out = [0] * len(cells)
    for bits in product(range(2), repeat=3):
        c = tuple(pairs[a][bits[a]] for a in I)
        out[index[c]] = (-1) ** sum(bits)
    return tuple(out)


def components(graph):
    unseen = set(graph)
    sizes = []
    while unseen:
        stack = [unseen.pop()]
        size = 0
        while stack:
            node = stack.pop()
            size += 1
            for neighbor in graph[node]:
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    stack.append(neighbor)
        sizes.append(size)
    return sorted(sizes)


# Each fixed (i,j) line must contain a single 1. The (i,k) margins
# force each row of its symbol array to be a permutation. Testing all
# remaining margins makes this enumeration exhaustive.
target = (1,) * len(lines)
fiber = set()
for rows in product(tuple(permutations(I)), repeat=3):
    t = tuple(int(rows[i][j] == k) for i, j, k in cells)
    if margins(t) == target:
        fiber.add(t)

pairs = tuple(combinations(I, 2))
unsigned = [cube(p) for p in product(pairs, repeat=3)]
signed = [tuple(s * x for x in m) for m in unsigned for s in (-1, 1)]
assert len(set(signed)) == 54
assert all(margins(m) == (0,) * len(lines) for m in signed)

# These eight cubes restrict to unit vectors in the free 2-by-2-by-2
# block. The zero line sums determine every remaining coordinate by
# replacing an index 2 with the negative sum over indices 0 and 1.
free = list(product(range(2), repeat=3))
anchors = [cube(tuple((i, 2) for i in c)) for c in free]
for j, m in enumerate(anchors):
    assert tuple(m[index[c]] for c in free) == tuple(int(i == j) for i in range(8))
for a, b in combinations(sorted(fiber), 2):
    diff = tuple(y - x for x, y in zip(a, b))
    assert diff == tuple(sum(diff[index[c]] * m[k] for c, m in zip(free, anchors))
                         for k in range(len(cells)))

cube_graph = {t: set() for t in fiber}
for t in fiber:
    for m in signed:
        u = tuple(x + y for x, y in zip(t, m))
        if u in fiber:
            cube_graph[t].add(u)

# Comparator: permit any exact margin-preserving move of degree at
# most six, where degree is half the L1 norm of a move.
degree_six_graph = {t: set() for t in fiber}
for a, b in combinations(sorted(fiber), 2):
    if sum(abs(x - y) for x, y in zip(a, b)) <= 12:
        degree_six_graph[a].add(b)
        degree_six_graph[b].add(a)

cube_sizes = components(cube_graph)
six_sizes = components(degree_six_graph)
assert len(fiber) == 12 and cube_sizes == [1] * 12 and six_sizes == [12]
print('Strictly positive two-way margin entries:', len(target))
print('Integer kernel basis size using checkerboard moves:', len(anchors))
print('Nonnegative integer tables in the fiber:', len(fiber))
print('Checkerboard graph component sizes:', cube_sizes)
print('Degree-at-most-six graph component sizes:', six_sizes)
