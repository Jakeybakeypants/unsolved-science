def validate_bck(table):
    n = len(table)
    assert all(len(row) == n and all(0 <= v < n for v in row) for row in table)
    for x in range(n):
        assert table[0][x] == 0 and table[x][0] == x and table[x][x] == 0
        for y in range(n):
            xy, yx = table[x][y], table[y][x]
            assert x == y or xy != 0 or yx != 0
            assert table[table[x][xy]][y] == 0
            for z in range(n):
                assert table[table[xy][table[x][z]]][table[z][y]] == 0


def commutativity_failures(table):
    failures = []
    for x in range(len(table)):
        for y in range(len(table)):
            lhs = table[x][table[x][y]]
            rhs = table[y][table[y][x]]
            if lhs != rhs:
                failures.append((x, y, lhs, rhs))
    return failures


def main():
    checked = 0
    for n in range(1, 41):
        candidate = [[max(x - y, 0) for y in range(n)] for x in range(n)]
        validate_bck(candidate)
        assert not commutativity_failures(candidate)
        checked += n * n

    witness = [[0 if x <= y else x for y in range(3)] for x in range(3)]
    validate_bck(witness)
    failures = commutativity_failures(witness)
    assert checked == 22140
    assert failures == [(1, 2, 1, 0), (2, 1, 0, 1)]
    print(f'Exact checks on one valid BCK algebra per size 1 through 40: {checked}/{checked} ordered pairs pass')
    print(f'Another valid BCK algebra of size 3: {len(failures)}/9 ordered pairs fail')
    print('Counterexample table:', witness)
    print('Failures as (x, y, x*(x*y), y*(y*x)):', failures)
    print('The exact finite-family result is true; the universal BCK identity is false.')


if __name__ == '__main__':
    main()
