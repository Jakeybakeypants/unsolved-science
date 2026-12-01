from itertools import product


def transpose(a):
    return tuple(zip(*a))


def multiply(a, b):
    return tuple(tuple(sum(x * y for x, y in zip(row, col))
                       for col in transpose(b)) for row in a)


def frustration(b):
    edges = [(i, j, sign) for i, row in enumerate(b)
             for j, sign in enumerate(row) if sign]
    return min(sum(left[i] * sign * right[j] < 0 for i, j, sign in edges)
               for left in product((-1, 1), repeat=4)
               for right in product((-1, 1), repeat=4))


def main():
    b = ((1, 1, 1, 1), (1, 0, 0, 1), (0, 1, 0, -1), (0, 0, 1, -1))
    c = ((0, 0, 0, -1), (0, 1, 1, -1), (1, 0, 1, 1), (1, 1, 0, 1))
    h = tuple(tuple(1 - 2 * (i == j) for j in range(4)) for i in range(4))
    assert multiply(h, b) == tuple(tuple(2 * x for x in row) for row in c)
    gram = multiply(transpose(b), b)
    assert gram == multiply(transpose(c), c)
    for matrix in (b, c):
        assert all(row[3] for row in matrix)
        assert all(sum(x != 0 for x in col) == 2 for col in transpose(matrix)[:3])
        assert sum(x != 0 for row in matrix for x in row) == 10
    f_b, f_c = frustration(b), frustration(c)
    assert (f_b, f_c) == (2, 1)
    print('Both graphs are connected, with 8 vertices and 10 edges.')
    print('Identical integer Gram matrices:', gram)
    print('For each signed adjacency matrix A, det(tI - A) = det(t^2 I - Gram).')
    print('Exact adjacency spectra are identical, including multiplicities.')
    print('Exact frustration indices from 256 switchings per graph:', f_b, f_c)
    print('The threshold frustration <= 1 is false for the first graph and true for the second.')


if __name__ == '__main__':
    main()
