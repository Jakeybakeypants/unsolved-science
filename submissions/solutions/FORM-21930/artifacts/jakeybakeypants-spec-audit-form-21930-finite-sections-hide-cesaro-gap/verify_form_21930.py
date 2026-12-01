from fractions import Fraction


def schreier_norm(vector):
    # For each possible minimum index i, take the i largest magnitudes
    # available at indices at least i. Zero coordinates can be discarded.
    support = sorted(i for i, value in vector.items() if value)
    best = Fraction(0)
    for i in support:
        magnitudes = sorted((abs(vector[j]) for j in support if j >= i), reverse=True)
        best = max(best, sum(magnitudes[:i], Fraction(0)))
    return best


def section(size, cutoff):
    # cutoff=None represents the identity on the infinite space.
    return tuple(tuple(int(i == j and (cutoff is None or j <= cutoff))
                       for j in range(1, size + 1))
                 for i in range(1, size + 1))


def mean_gap(indices, cutoff):
    m = len(indices) // 2
    weight = Fraction(1, 2 * m)
    difference = {i: (-weight if k < m else weight)
                  for k, i in enumerate(indices)
                  if cutoff is None or i <= cutoff}
    return schreier_norm(difference)


print('Exact finite-section ambiguity for positive domination on Schreier space')
print('Good pair: S=P_N, T=P_N; bad-premise pair: S=P_N, T=I')
for n in (4, 16, 64):
    s = section(n, n)
    good = section(n, n)
    bad = section(n, None)
    assert good == bad == s
    assert all(0 <= a <= b for sa, tb in zip(s, bad) for a, b in zip(sa, tb))
    print(f'N={n}: all {n*n} entries of the two T sections agree; both domination checks hold')
    for m in (1, 4, 16, 64):
        for stride in (1, 3):
            indices = [n + stride * j for j in range(1, 2 * m + 1)]
            tail = indices[m:]
            assert len(tail) == m and min(tail) >= m
            good_gap = mean_gap(indices, n)
            bad_gap = mean_gap(indices, None)
            assert good_gap == 0 and bad_gap >= Fraction(1, 2)
            print(f'  m={m:2}, stride={stride}: exact mean gaps P_N={good_gap}, I={bad_gap}; tail lower bound=1/2')

print('General certificate: for ANY increasing tail subsequence, its entries m+1 through 2m form an admissible set of size m.')
print('On that set the difference between the 2m-term and m-term means of I has magnitude 1/(2m) per coordinate.')
print('Thus no subsequence of the tail basis has norm-Cauchy means under I, although P_N has finite rank and kills the tail.')
print('This separates the operator-class premise, not the truth of the domination conjecture.')
