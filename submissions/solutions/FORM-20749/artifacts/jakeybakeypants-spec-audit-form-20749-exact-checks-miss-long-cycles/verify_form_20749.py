from itertools import combinations, permutations


def edge_universe(n):
    return [(u, v) for u in range(n) for v in range(n) if u != v]


def short_cycle_patterns(n, edges, cap):
    edge_bits = {edge: 1 << i for i, edge in enumerate(edges)}
    patterns = []
    for length in range(2, min(n, cap) + 1):
        for vertices in combinations(range(n), length):
            for tail in permutations(vertices[1:]):
                cycle = (vertices[0],) + tail
                required = sum(edge_bits[u, v] for u, v in zip(cycle, cycle[1:] + cycle[:1]))
                patterns.append((required, frozenset(vertices)))
    return patterns


def short_cycle_optimum(n, graph, patterns):
    cycles = [vertices for required, vertices in patterns if graph & required == required]
    for k in range(n + 1):
        for deleted in combinations(range(n), k):
            if all(not cycle.isdisjoint(deleted) for cycle in cycles):
                return k
    raise AssertionError('Missing full deletion set')


def acyclic_after_deletion(n, arcs, deleted):
    remaining = set(range(n)).difference(deleted)
    while remaining:
        incoming = {v for u, v in arcs if u in remaining and v in remaining}
        sources = remaining - incoming
        if not sources:
            return False
        remaining.difference_update(sources)
    return True


def exact_optimum(n, graph, edges):
    arcs = [edge for i, edge in enumerate(edges) if graph & (1 << i)]
    for k in range(n + 1):
        for deleted in combinations(range(n), k):
            if acyclic_after_deletion(n, arcs, deleted):
                return k
    raise AssertionError('Missing full deletion set')


def main():
    cap = 4
    graphs = 0
    decisions = 0
    for n in range(1, cap + 1):
        edges = edge_universe(n)
        patterns = short_cycle_patterns(n, edges, cap)
        for graph in range(1 << len(edges)):
            candidate = short_cycle_optimum(n, graph, patterns)
            oracle = exact_optimum(n, graph, edges)
            for k in range(n + 1):
                assert (candidate <= k) == (oracle <= k)
                decisions += 1
            graphs += 1
    assert (graphs, decisions) == (4165, 20750)
    print(f'Exhaustive finite check: {graphs} labeled digraphs, {decisions} budget decisions, zero mismatches')

    n = cap + 1
    edges = edge_universe(n)
    cycle = {(u, (u + 1) % n) for u in range(n)}
    graph = sum(1 << i for i, edge in enumerate(edges) if edge in cycle)
    candidate = short_cycle_optimum(n, graph, short_cycle_patterns(n, edges, cap))
    oracle = exact_optimum(n, graph, edges)
    assert (candidate, oracle) == (0, 1)
    print(f'Directed {n}-cycle: candidate optimum {candidate}, true optimum {oracle}')
    print('At budget k=0 the candidate returns YES and the exact oracle returns NO.')


if __name__ == '__main__':
    main()
