from itertools import combinations

n = 5
edges = {(i, (i + 1) % n) for i in range(n)}
edges = {tuple(sorted(edge)) for edge in edges}


def column(entries):
    return tuple(entries.get(i, 0) for i in range(n))


def gram(columns):
    return tuple(tuple(sum(c[i] * c[j] for c in columns) for j in range(n)) for i in range(n))


target = tuple(tuple(17 if i == j else 4 if tuple(sorted((i, j))) in edges else 0 for j in range(n)) for i in range(n))
five_columns = [column({i: 1, (i + 1) % n: 4}) for i in range(n)]
ten_columns = [column({i: 2, (i + 1) % n: 2}) for i in range(n)]
ten_columns.extend(column({i: 3}) for i in range(n))
positive_edges = {(i, j) for i, j in combinations(range(n), 2) if target[i][j] > 0}
assert positive_edges == edges
triangle_count = sum(all(pair in positive_edges for pair in combinations(triple, 2)) for triple in combinations(range(n), 3))
assert triangle_count == 0

# Nonnegativity forces every column support to be a clique in the positive-entry graph.
# A triangle-free graph allows each column to cover at most one positive edge.
lower_bound = len(positive_edges)
assert lower_bound == len(five_columns) == 5
for columns in (five_columns, ten_columns):
    assert all(value >= 0 for c in columns for value in c)
    supports = {tuple(i for i, value in enumerate(c) if value > 0) for c in columns}
    assert len(supports) == len(columns)
    product = gram(columns)
    residual = max(abs(product[i][j] - target[i][j]) for i in range(n) for j in range(n))
    assert residual == 0
    print(f'Factor width {len(columns)}: max absolute residual {residual}, distinct supports {len(supports)}')

cp_rank = len(five_columns)
assert len(ten_columns) == 2 * cp_rank
print(f'Positive edges: {len(positive_edges)}, triangles: {triangle_count}')
print(f'Certified cp-rank: {cp_rank}. The second exact factor has width {len(ten_columns)}.')
