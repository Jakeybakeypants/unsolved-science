from itertools import permutations


def exact_certificates(vertex_count, edges):
    edge_count = len(edges)
    total_labels = vertex_count + edge_count
    total_weight = sum(range(1, total_labels + 1)) + sum(range(1, edge_count + 1))
    magic, remainder = divmod(total_weight, vertex_count)
    assert remainder == 0
    required_vertex_labels = list(range(edge_count + 1, total_labels + 1))
    hits = []
    for edge_labels in permutations(range(1, edge_count + 1)):
        incident_sums = [0] * vertex_count
        for (u, v), label in zip(edges, edge_labels):
            incident_sums[u] += label
            incident_sums[v] += label
        vertex_labels = tuple(magic - value for value in incident_sums)
        if sorted(vertex_labels) == required_vertex_labels:
            weights = tuple(a + b for a, b in zip(vertex_labels, incident_sums))
            assert weights == (magic,) * vertex_count
            hits.append((edge_labels, vertex_labels, weights))
    return magic, hits


path = [(0, 1), (1, 2), (2, 3), (3, 4)]
star = [(0, 1), (0, 2), (0, 3), (0, 4)]
path_magic, path_hits = exact_certificates(5, path)
star_magic, star_hits = exact_certificates(5, star)
assert path_magic == star_magic == 11
assert len(path_hits) == 2 and len(star_hits) == 0
print('Both connected trees: 5 vertices, 4 edges, forced magic constant 11')
print(f'P5: {len(path_hits)} valid certificates among 24 edge permutations')
print(f'P5 witness (edge labels, vertex labels, vertex weights): {path_hits[0]}')
print(f'K1,4: {len(star_hits)} valid certificates among 24 edge permutations')
print(f'K1,4 center must have vertex label {star_magic - sum(range(1, 5))}, outside the allowed range 5 through 9')