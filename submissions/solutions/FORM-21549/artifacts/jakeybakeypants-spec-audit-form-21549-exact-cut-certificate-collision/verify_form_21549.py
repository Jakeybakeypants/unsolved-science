from collections import Counter


def perfect_matchings(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)

    def visit(remaining):
        if not remaining:
            yield ()
            return
        u = min(remaining)
        for v in adj[u]:
            if v in remaining:
                for tail in visit(remaining - {u, v}):
                    yield ((u, v),) + tail

    return list(visit(set(range(n))))


def matching_covered(n, edges):
    reached = {0}
    while True:
        expanded = reached | {v for u, v in edges if u in reached} | {u for u, v in edges if v in reached}
        if expanded == reached:
            break
        reached = expanded
    matchings = perfect_matchings(n, edges)
    covered = {edge for matching in matchings for edge in matching}
    assert len(reached) == n and matchings and covered == edges
    return matchings


def contraction(edges, keep_left):
    def label(v):
        if (v < 7) == keep_left:
            return v % 7
        return 7

    contracted = set()
    for u, v in edges:
        a, b = sorted((label(u), label(v)))
        if a != b:
            contracted.add((a, b))
    return contracted


ports = (1, 3, 4, 5, 6)
cycles = {tuple(sorted((base + i, base + (i + 1) % 7))) for base in (0, 7) for i in range(7)}


def audit(name, images):
    cut = {(u, 7 + v) for u, v in zip(ports, images)}
    edges = cycles | cut
    matchings = matching_covered(14, edges)
    sides = tuple(contraction(edges, keep_left) for keep_left in (True, False))
    local = tuple((8, len(side), len(matching_covered(8, side))) for side in sides)
    histogram = Counter(sum(edge in cut for edge in matching) for matching in matchings)
    print(f'{name}: n=14, m={len(edges)}, cut size={len(cut)}, contractions (n, m, perfect matchings)={local}')
    print(f'  Exact crossing histogram: {dict(sorted(histogram.items()))}; tight={set(histogram) == {1}}')
    return sides, histogram


straight, straight_counts = audit('Straight pairing', ports)
twisted, twisted_counts = audit('Twisted pairing', (1, 4, 3, 6, 5))
assert straight == twisted
assert straight_counts == {1: 5, 3: 3}
assert twisted_counts == {1: 5}
print('Both labeled contraction pairs are identical and matching covered. Only the twisted cut is tight.')
