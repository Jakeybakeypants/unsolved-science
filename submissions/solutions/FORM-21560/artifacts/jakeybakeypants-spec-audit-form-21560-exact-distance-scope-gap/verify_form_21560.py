from collections import deque
from itertools import combinations


def distance_metrics(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    total = diameter = 0
    for root in range(n):
        dist = [-1] * n
        dist[root] = 0
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        if -1 in dist:
            return None
        total += sum(dist[root + 1:])
        diameter = max(diameter, max(dist))
    return total, diameter


def scan(n):
    possible = tuple(combinations(range(n), 2))
    connected = 0
    diameters = {}
    for mask in range(1 << len(possible)):
        edges = [edge for i, edge in enumerate(possible) if (mask >> i) & 1]
        metrics = distance_metrics(n, edges)
        if metrics is not None:
            connected += 1
            total, diameter = metrics
            diameters.setdefault(total, set()).add(diameter)
    ambiguous = sorted(total for total, values in diameters.items() if len(values) > 1)
    return connected, ambiguous


def main():
    for n, expected_count in enumerate((1, 1, 4, 38), start=1):
        count, ambiguous = scan(n)
        assert count == expected_count and not ambiguous
        print(f'n={n}: {count} connected labeled graphs; 0 distance-sum buckets with conflicting diameters')
    count, ambiguous = scan(5)
    assert count == 728 and 15 in ambiguous
    print(f'n=5: {count} connected labeled graphs; conflicting diameters at distance sums {ambiguous}')
    cycle = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]
    witness = [(0, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
    a = distance_metrics(5, cycle)
    b = distance_metrics(5, witness)
    assert a == (15, 2) and b == (15, 3)
    print(f'Witnesses: same n=5 and exact mean distance 15/10=3/2; diameters {a[1]} and {b[1]}')
    print('An exhaustive integer check through order 4 establishes the bounded claim, but the order-5 witnesses disprove its unrestricted counterpart.')


if __name__ == '__main__':
    main()
