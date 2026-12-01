from collections import Counter, deque
from math import isqrt


def graph_signature(edges):
    adjacency = [set() for _ in range(10)]
    assert len(edges) == 9
    for u, v in edges:
        assert u != v and v not in adjacency[u]
        adjacency[u].add(v)
        adjacency[v].add(u)
    degrees = [len(neighbors) for neighbors in adjacency]
    assert Counter(degrees) == {1: 5, 2: 2, 3: 3}

    diameter = 0
    for start in range(10):
        distance = {start: 0}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        assert len(distance) == 10
        diameter = max(diameter, max(distance.values()))

    pairs = Counter(tuple(sorted((degrees[u], degrees[v]))) for u, v in edges)
    assert pairs[(1, 1)] == 0
    counts = tuple(pairs[pair] for pair in [(3, 3), (2, 3), (2, 2), (1, 3), (1, 2)])
    return counts, diameter


scale = 10**6
radicands = (27, 19, 12, 13, 7)


def index_bounds(counts):
    lower = 0
    upper = 0
    for count, radicand in zip(counts, radicands):
        scaled_square = radicand * scale**2
        root_floor = isqrt(scaled_square)
        lower += count * root_floor
        upper += count * (root_floor + (root_floor**2 < scaled_square))
    return lower, upper


common = [(0, 1), (1, 2), (0, 3), (3, 5), (4, 6), (1, 8), (2, 9)]
first = common + [(0, 4), (2, 7)]
second = common + [(2, 4), (0, 7)]
first_counts, first_diameter = graph_signature(first)
second_counts, second_diameter = graph_signature(second)
assert first_counts == second_counts == (2, 2, 0, 3, 2)
assert (first_diameter, second_diameter) == (5, 6)

# The five nonleaf vertices induce a tree with four edges.
# At most two edges join degree-3 vertices and at most one joins degree-2 vertices.
# The degree sums determine the remaining counts by leaf incidence.
patterns = set()
for count_33 in range(3):
    for count_22 in range(2):
        count_23 = 4 - count_33 - count_22
        count_13 = 9 - 2 * count_33 - count_23
        count_12 = 4 - 2 * count_22 - count_23
        if min(count_13, count_12) >= 0 and count_13 + count_12 == 5:
            patterns.add((count_33, count_23, count_22, count_13, count_12))
assert len(patterns) == 5 and first_counts in patterns
_, witness_upper = index_bounds(first_counts)
gap = min(index_bounds(counts)[0] - witness_upper for counts in patterns - {first_counts})
assert gap > 0
print(f'Checked all {len(patterns)} candidate edge-count patterns using integer inequalities.')
print('Exact minimum: 2 sqrt(27) + 2 sqrt(19) + 3 sqrt(13) + 2 sqrt(7)')
print(f'Every other pattern exceeds the minimum by at least {gap}/{scale}.')
print(f'Two minimizing trees have diameters {first_diameter} and {second_diameter}.')
