from itertools import combinations


def overlap(a, b, c, d):
    # For axis-aligned segments, intersecting bounding boxes give the exact intersection.
    lo = tuple(max(min(a[k], b[k]), min(c[k], d[k])) for k in range(2))
    hi = tuple(min(max(a[k], b[k]), max(c[k], d[k])) for k in range(2))
    return None if any(x > y for x, y in zip(lo, hi)) else (lo, hi)


def audit(m):
    backbone = [(i, i + 1) for i in range(2 * m - 1)]
    contacts = [(i, i + m) for i in range(m)]
    edges = backbone + contacts
    pos = {i: (i % m, 1 - i // m) for i in range(2 * m)}
    paths = {edge: [pos[edge[0]], pos[edge[1]]] for edge in edges}
    paths[(m - 1, m)] = [pos[m - 1], (m, 1), (m, 2), (-1, 2), (-1, 0), pos[m]]
    segments = []
    for edge, path in paths.items():
        for j, (a, b) in enumerate(zip(path, path[1:])):
            assert (a[0] == b[0]) != (a[1] == b[1])
            segments.append((edge, j, a, b))
    for (edge, j, a, b), (other, k, c, d) in combinations(segments, 2):
        hit = overlap(a, b, c, d)
        if hit is None:
            continue
        if edge == other:
            assert k == j + 1 and hit == (b, b) and b == c
        else:
            allowed = {pos[v] for v in set(edge) & set(other)}
            assert hit[0] == hit[1] and hit[0] in allowed
    print(f'{2 * m} vertices, {len(edges)} edges: unrestricted optimum = 0 (checked planar drawing)')

    # Alternating endpoints force a crossing for any two arcs on the same side.
    forced = sum(a < c < b < d or c < a < d < b
                 for (a, b), (c, d) in combinations(contacts, 2))
    # Upper-half-plane semicircles have equal diameter m. Each pair with
    # center separation strictly between 0 and m crosses exactly once there.
    semicircle_hits = sum(0 < abs(a + b - c - d) < 2 * m
                          for (a, b), (c, d) in combinations(contacts, 2))
    assert forced == semicircle_hits == m * (m - 1) // 2
    print(f'Same graph, fixed backbone order, all contacts on one side: optimum = {forced}')
    print(f'Zero-crossing decision: unrestricted YES, fixed-order one-side NO')


if __name__ == '__main__':
    audit(8)
    audit(16)
