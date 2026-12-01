from itertools import product

M = 32
A = (-M, -M)
B = (M, M)
TANGENTIAL = {A, B}


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def sub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def norm2(x):
    return x[0] * x[0] + x[1] * x[1]


def edge(kind, x, y):
    return (kind, min(x, y), max(x, y))


def exact_edges(radius):
    coords = range(-radius, radius + 1)
    normal = set(product(coords, repeat=2)) - TANGENTIAL
    edges = set()
    for x in normal:
        # Momentum fixes the candidate endpoint for each edge type.
        y = sub(add(x, B), A)
        if y in normal and norm2(x) + norm2(B) == norm2(y) + norm2(A):
            edges.add(edge('black', x, y))
        y = sub(add(A, B), x)
        if y in normal and x != y and norm2(x) + norm2(y) == norm2(A) + norm2(B):
            edges.add(edge('red', x, y))
    return edges


# The submitted graph claims this single edge is the entire edge set.
claimed = {edge('red', (-M, M), (M, -M))}
for radius, expected_missing in ((M, 0), (M + 1, 2), (2 * M, 64)):
    reference = exact_edges(radius)
    missing = reference - claimed
    assert claimed <= reference
    assert len(missing) == expected_missing
    assert all(e[0] == 'black' for e in missing)
    print(f'radius={radius}: exact_match={claimed == reference}, matched={len(claimed)}/{len(reference)}, missing={len(missing)}')

x, y = (-M + 1, -M - 1), (M + 1, M - 1)
assert edge('black', x, y) in exact_edges(M + 1) - claimed
assert add(x, B) == add(y, A)
assert norm2(x) + norm2(B) == norm2(y) + norm2(A)
print(f'First expanded box witness: {x} -> {y}, shared momentum {add(x, B)}, shared quadratic energy {norm2(x) + norm2(B)}')
print('For every nonzero integer t, the pair (-M+t, -M-t), (M+t, M-t) satisfies the same black-edge equations and avoids both tangential modes.')
