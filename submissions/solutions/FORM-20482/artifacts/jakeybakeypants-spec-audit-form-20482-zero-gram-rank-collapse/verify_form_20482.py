from itertools import product


def transpose(matrix):
    return tuple(zip(*matrix))


def gram(matrix, p):
    return tuple(tuple(sum(a * b for a, b in zip(row, other)) % p
                       for other in matrix) for row in matrix)


def exact_gram_check(matrix, p):
    n = len(matrix)
    return (all(len(row) == n and all(a in (-1, 1) for a in row)
                for row in matrix)
            and gram(matrix, p) == tuple(tuple(n % p if i == j else 0
                                                for j in range(n))
                                          for i in range(n)))


def rank(matrix, p):
    rows = [[a % p for a in row] for row in matrix]
    r = 0
    for j in range(len(rows[0])):
        pivot = next((i for i in range(r, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        inv = pow(rows[r][j], -1, p)
        rows[r] = [(a * inv) % p for a in rows[r]]
        for i in range(r + 1, len(rows)):
            factor = rows[i][j]
            rows[i] = [(a - factor * b) % p for a, b in zip(rows[i], rows[r])]
        r += 1
        if r == len(rows):
            break
    return r


def main():
    p, n = 3, 6
    signs = tuple(product((-1, 1), repeat=n))
    passing = set()
    for tail in product((-1, 1), repeat=n - 1):
        u = (1,) + tail
        for v in signs:
            matrix = tuple(tuple(a * b for b in v) for a in u)
            assert exact_gram_check(matrix, p)
            assert rank(matrix, p) == 1
            passing.add(matrix)
    assert len(passing) == 2 ** (2 * n - 1) == 2048

    j6 = tuple((1,) * n for _ in range(n))
    block = tuple((1,) * n if i < 3 else (1, 1, 1, -1, -1, -1)
                  for i in range(n))
    assert exact_gram_check(j6, p) and exact_gram_check(block, p)
    assert gram(j6, p) == gram(block, p) == tuple((0,) * n for _ in range(n))
    assert (rank(j6, p), rank(block, p)) == (1, 2)
    assert j6 not in transpose(block) and block not in passing

    control = ((1,),)
    for _ in range(3):
        control = tuple(row + row for row in control) + tuple(
            row + tuple(-a for a in row) for row in control)
    assert exact_gram_check(control, p) and rank(control, p) == 8
    print('GF(3), order 6: 2048 distinct rank-one sign matrices pass the exact Gram check.')
    print('GF(3), order 6: rank-one and rank-two witnesses have the same zero Gram matrix.')
    print('GF(3), order 6: every zero-Gram row space lies in its orthogonal complement, so rank is at most 3; no passing matrix is invertible.')
    print('GF(3), order 8 control: the same check passes a full-rank matrix with Gram diagonal 2.')


if __name__ == '__main__':
    main()
