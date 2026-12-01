from fractions import Fraction
from itertools import combinations


def hilbert(i, j):
    return Fraction(1, i + j + 1)


def determinant(entry, rows, cols):
    matrix = [[entry(i, j) for j in cols] for i in rows]
    size = len(rows)
    value = Fraction(1)
    for k in range(size):
        pivot_row = next((i for i in range(k, size) if matrix[i][k]), None)
        if pivot_row is None:
            return Fraction(0)
        if pivot_row != k:
            matrix[k], matrix[pivot_row] = matrix[pivot_row], matrix[k]
            value = -value
        pivot = matrix[k][k]
        value *= pivot
        for i in range(k + 1, size):
            factor = matrix[i][k] / pivot
            for j in range(k + 1, size):
                matrix[i][j] -= factor * matrix[k][j]
            matrix[i][k] = Fraction(0)
    return value


def run_demo(prefix_size):
    n = prefix_size
    replacement = Fraction(1, 8 * n * n)

    def modified(i, j):
        if i == j == n:
            return replacement
        return hilbert(i, j)

    count = 0
    for order in range(1, n + 1):
        index_sets = list(combinations(range(n), order))
        for rows in index_sets:
            for cols in index_sets:
                original = determinant(hilbert, rows, cols)
                candidate = determinant(modified, rows, cols)
                assert original == candidate and candidate > 0
                count += 1

    witness = (n - 1, n)
    original = determinant(hilbert, witness, witness)
    candidate = determinant(modified, witness, witness)
    assert replacement > 0 and original > 0 and candidate < 0
    print(f'{n} x {n} prefix: {count} nonempty minors agree exactly and are positive')
    print(f'Rows and columns {witness} (zero-based): Hilbert minor = {original}, modified minor = {candidate}')
    print(f'The only changed entry is ({n}, {n}), whose new value {replacement} is positive')


if __name__ == '__main__':
    run_demo(5)
