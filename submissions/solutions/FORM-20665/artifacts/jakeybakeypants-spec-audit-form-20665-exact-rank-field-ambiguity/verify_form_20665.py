from fractions import Fraction
from itertools import product


def exact_rank(matrix, modulus=None):
    if modulus is None:
        rows = [[Fraction(x) for x in row] for row in matrix]
    else:
        rows = [[x % modulus for x in row] for row in matrix]
    rank = 0
    for col in range(len(rows[0])):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][col]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        value = rows[rank][col]
        inverse = 1 / value if modulus is None else pow(value, -1, modulus)
        for i in range(rank + 1, len(rows)):
            factor = rows[i][col] * inverse
            for j in range(col, len(rows[0])):
                x = rows[i][j] - factor * rows[rank][j]
                rows[i][j] = x if modulus is None else x % modulus
        rank += 1
        if rank == len(rows):
            break
    return rank


def main():
    prime = 11
    total = 0
    mismatches = 0
    for a, b, c, d in product(range(-2, 3), repeat=4):
        matrix = ((a, b), (c, d))
        mismatches += exact_rank(matrix) != exact_rank(matrix, prime)
        total += 1
    print(f'Exhaustive 2x2 suite on entries -2 through 2: {total - mismatches}/{total} exact rank matches')
    assert (total, mismatches) == (625, 0)
    witnesses = (
        ('same shape, larger entries', ((1, 0), (0, 11))),
        ('same entry alphabet, larger shape', ((2, 1, 0), (-1, 2, 1), (1, 0, 2))),
    )
    for label, matrix in witnesses:
        rational = exact_rank(matrix)
        modular = exact_rank(matrix, prime)
        print(f'{label}: matrix={matrix}, rank over Q={rational}, rank over F_{prime}={modular}')
        assert rational == len(matrix) and modular == rational - 1


if __name__ == '__main__':
    main()
