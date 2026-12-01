def section(n, d, coefficient):
    return [[int(i == j) + coefficient * int(i == j + d) for j in range(n)] for i in range(n)]


def verify_inverse(n, d):
    a = section(n, d, 2)
    b = [[(-2) ** ((i - j) // d) if i >= j and (i - j) % d == 0 else 0 for j in range(n)] for i in range(n)]
    for i, row in enumerate(a):
        assert row[i] == 1 and not any(row[i + 1:])
        assert [(j, v) for j, v in enumerate(row) if v] == ([(i - d, 2)] if i >= d else []) + [(i, 1)]
        for j in range(n):
            assert b[i][j] + (2 * b[i - d][j] if i >= d else 0) == int(i == j)
    m = (n - 1) // d
    entry = abs(b[m * d][0])
    assert entry == 2 ** m
    return entry


def main():
    cutoff = 16
    d = cutoff
    for n in range(1, cutoff + 1):
        assert section(n, d, 2) == section(n, d, 0)
    print(f'All sections of sizes 1 through {cutoff} are entrywise identical to identity.')
    print('Every larger section is also unit lower triangular, hence has determinant 1.')
    for m in (1, 4, 8, 20):
        n = m * d + 1
        entry = verify_inverse(n, d)
        print(f'n={n}: det=1; exact inverse entry magnitude={entry}; induced 2-norm is at least {entry}.')
    print('For every m, the inverse entry at row md, column 0 is (-2)^m by the shift recurrence.')
    print('Thus the section inverses are unbounded, whereas the identity section inverses have norm 1.')


if __name__ == '__main__':
    main()
