from fractions import Fraction
from functools import cache
from itertools import combinations, permutations

vertices = range(4)
edges = tuple(combinations(vertices, 2))
edge_bits = tuple(1 << i for i in range(len(edges)))
full = (1 << len(edges)) - 1

# Represent each nontrivial cut by its side containing vertex 0.
cuts = [
    sum(bit for bit, (u, v) in zip(edge_bits, edges)
        if ((side >> u) ^ (side >> v)) & 1)
    for side in range(1, (1 << len(vertices)) - 1, 2)
]
connected = tuple(all(graph & cut for cut in cuts) for graph in range(full + 1))


def decided(present, absent):
    # Monotonicity makes agreement of the extreme completions sufficient.
    return connected[present] == connected[full ^ absent]


@cache
def deterministic_depth(present, absent):
    if decided(present, absent):
        return 0
    return 1 + min(
        max(deterministic_depth(present | bit, absent),
            deterministic_depth(present, absent | bit))
        for bit in edge_bits if not ((present | absent) & bit)
    )


def query_count(graph, order):
    present = absent = 0
    for count, bit in enumerate(order, start=1):
        if graph & bit:
            present |= bit
        else:
            absent |= bit
        if decided(present, absent):
            assert connected[present] == connected[graph]
            return count
    raise AssertionError('A complete assignment must decide connectivity')


orders = tuple(permutations(edge_bits))
totals = [sum(query_count(graph, order) for order in orders)
          for graph in range(full + 1)]
depth = deterministic_depth(0, 0)
worst_expected = Fraction(max(totals), len(orders))
assert (len(totals), len(orders)) == (64, 720)
assert depth == len(edges) == 6
assert worst_expected == Fraction(28, 5) < depth
print(f'Checked {len(totals)} labeled graphs and {len(orders)} edge orders per graph.')
print(f'Optimal deterministic worst-case depth: {depth} edge queries.')
print(f'Zero-error randomized strategy, maximum over graphs of expected cost: {worst_expected} edge queries.')
print(f'Exact gap: {depth - worst_expected} edge queries. Only the randomized expected cost falls below six.')
