from fractions import Fraction
from itertools import permutations


def audit_prefix(n):
    # Distances are scaled by 2**n to make every check integral.
    points = [(side, i) for side in range(2) for i in range(1, n + 1)]
    size = len(points)
    scale = 1 << n
    d = [[0 if (a, i) == (b, j) else scale if a == b
          else 1 << (n - min(i, j)) for b, j in points] for a, i in points]
    for x, y, u, v in permutations(range(size), 4):
        assert d[x][y] <= d[x][u] + d[u][v] + d[v][y]
    best_num, best_den = 1, 1
    for x in range(size):
        for y in range(size):
            if x == y:
                continue
            for z in range(size):
                num, den = d[x][y], d[x][z] + d[z][y]
                if num * best_den > best_num * den:
                    best_num, best_den = num, den
    optimum = Fraction(best_num, best_den)
    assert optimum == Fraction(scale, 3)
    checks = size * (size - 1) * (size - 2) * (size - 3)
    print(f'n={n}: all {checks} distinct quadruples pass at rectangular factor 1; minimum triangle factor={optimum}')


for n in (2, 4, 8, 12):
    audit_prefix(n)

# In the infinite family, same-side endpoints at n-1 and n and an
# opposite-side intermediate at n give triangle ratio 2**n / 3.
for bound in (1, 1000, 10**12):
    n = (3 * bound).bit_length()
    ratio = Fraction(1 << n, 3)
    assert ratio > bound
    print(f'Exact counterexample to triangle factor {bound}: indices {n-1}, {n}, {n}; required factor={ratio}')
print('Every finite prefix has a finite triangle factor, but no finite factor works on the full space.')
