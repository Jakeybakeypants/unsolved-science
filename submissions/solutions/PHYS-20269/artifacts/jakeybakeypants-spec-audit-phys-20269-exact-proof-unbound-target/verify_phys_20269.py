from fractions import Fraction

N = 12


def cycle_adjacency(block_sizes):
    adjacency = [[0] * N for _ in range(N)]
    offset = 0
    for size in block_sizes:
        for i in range(size):
            u = offset + i
            v = offset + (i + 1) % size
            adjacency[u][v] = adjacency[v][u] = 1
        offset += size
    assert offset == N
    return adjacency


def rank(matrix):
    rows = [[Fraction(value) for value in row] for row in matrix]
    pivots = 0
    for col in range(len(rows[0])):
        pivot = next((i for i in range(pivots, len(rows)) if rows[i][col]), None)
        if pivot is None:
            continue
        rows[pivots], rows[pivot] = rows[pivot], rows[pivots]
        for i in range(pivots + 1, len(rows)):
            factor = rows[i][col] / rows[pivots][col]
            rows[i] = [a - factor * b for a, b in zip(rows[i], rows[pivots])]
        pivots += 1
    return pivots


def audit(block_sizes):
    adjacency = cycle_adjacency(block_sizes)
    degree = tuple(map(sum, adjacency))
    laplacian = [[degree[i] * int(i == j) - adjacency[i][j] for j in range(N)] for i in range(N)]
    initial = [Fraction(int(i < N // 2)) for i in range(N)]
    mean = sum(initial) / N
    first_update = [initial[i] - sum(a * b for a, b in zip(row, initial)) / 4 for i, row in enumerate(laplacian)]
    nullity = N - rank(laplacian)
    assert sum(first_update) / N == mean
    return degree, mean, nullity, first_update == initial


def main():
    connected = audit((12,))
    split = audit((6, 6))
    assert connected[:2] == split[:2] == ((2,) * N, Fraction(1, 2))
    assert connected[2:] == (1, False)
    assert split[2:] == (2, True)
    for name, result in [('12-cycle', connected), ('two 6-cycles', split)]:
        degree, mean, nullity, polarized_fixed = result
        print(f'{name}: vertices={N}, edges={sum(degree) // 2}, degree={degree[0]}, conserved mean={mean}, fixed-space dimension={nullity}, polarized profile fixed={polarized_fixed}')
    print('Exact verdict on all fixed points being consensus: TRUE on the 12-cycle, FALSE on the two 6-cycles.')
    print('The supplied criteria bind neither the admissible graph class nor the proposition to be proved.')


if __name__ == '__main__':
    main()
