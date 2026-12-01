import itertools


def count_islands(a, weak=False, exclude_whole=False):
    # An island is a contiguous block whose every element is larger than
    # every outside neighbour (the 1-D case of the Czedli rectangular-table notion).
    n = len(a)
    cnt = 0
    for i in range(n):
        for j in range(i, n):
            if exclude_whole and i == 0 and j == n - 1:
                continue
            m = min(a[i:j + 1])
            nb = []
            if i > 0:
                nb.append(a[i - 1])
            if j < n - 1:
                nb.append(a[j + 1])
            if weak:
                ok = all(m >= x for x in nb)
            else:
                ok = all(m > x for x in nb)
            if ok:
                cnt += 1
    return cnt


print('FORM-21194 spec audit: the same "maximum number of islands" problem gives different exact answers under unstated conventions')
print('n | A strict+distinct, whole board counts | B strict+distinct, whole board excluded | C ties allowed (weak), constant row')
rows = []
for n in range(1, 8):
    best_a = 0
    best_b = 0
    for p in itertools.permutations(range(n)):
        best_a = max(best_a, count_islands(p))
        best_b = max(best_b, count_islands(p, exclude_whole=True))
    c = count_islands([0] * n, weak=True)
    rows.append((n, best_a, best_b, c))
    print(n, '|', best_a, '|', best_b, '|', c)

# Exact, zero-approximation, fully reproducible - yet the numbers disagree across conventions.
assert all(r[1] != r[2] for r in rows), 'A and B should differ for every n'
assert rows[-1][3] == 7 * 8 // 2
assert rows[-1][3] > rows[-1][1] * 2
print('A vs B differ for every n tested; C grows quadratically (n(n+1)/2) while A, B grow linearly.')
print('Conclusion: the entry names no theorem, no island definition, no board shape and no target value.')
print('An exact_numeric_verifier cannot decide which finite table is the "correct" one, so any self-consistent small-case table passes the stated criteria.')
