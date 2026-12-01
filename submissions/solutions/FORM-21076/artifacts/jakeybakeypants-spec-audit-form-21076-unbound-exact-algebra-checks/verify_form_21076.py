from itertools import permutations, product


def make_table(elements, multiply):
    index = {element: i for i, element in enumerate(elements)}
    return tuple(tuple(index[multiply(a, b)] for b in elements) for a in elements)


def check_table(table):
    n = len(table)
    elements = range(n)
    assert all(len(row) == n for row in table)
    assert all(0 <= entry < n for row in table for entry in row)
    assert all(table[0][a] == table[a][0] == a for a in elements)
    assert all(any(table[a][b] == table[b][a] == 0 for b in elements) for a in elements)
    associative = sum(table[table[a][b]][c] == table[a][table[b][c]]
                      for a, b, c in product(elements, repeat=3))
    commuting = sum(table[a][b] == table[b][a]
                    for a, b in product(elements, repeat=2))
    return associative, commuting


cyclic = make_table(tuple(range(6)), lambda a, b: (a + b) % 6)
symmetric = make_table(tuple(permutations(range(3))),
                       lambda a, b: tuple(a[b[i]] for i in range(3)))
cyclic_result = check_table(cyclic)
symmetric_result = check_table(symmetric)
assert cyclic_result == (216, 36)
assert symmetric_result == (216, 18)
for name, (associative, commuting) in [('C6', cyclic_result), ('S3', symmetric_result)]:
    print(f'{name}: identity and inverses verified, associative triples {associative}/216, commuting pairs {commuting}/36')
print('A complete exact check on C6 certifies commutativity for that table. S3 gives 18 ordered counterexamples to the same property at the same order.')
