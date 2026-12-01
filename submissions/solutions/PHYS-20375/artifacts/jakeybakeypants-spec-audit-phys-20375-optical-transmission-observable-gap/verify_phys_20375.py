from fractions import Fraction as F


def mean(values):
    values = tuple(values)
    return sum(values, F(0)) / len(values)


def measure(vectors):
    matrices = []
    totals = []
    widths = []
    for v in vectors:
        gamma = sum(a * a for a in v)
        totals.append(gamma)
        widths.append(tuple(a * a for a in v))
        # At the center of a single resonance, S = I - 2 vv^T / Gamma.
        s = tuple(tuple(F(int(i == j)) - F(2 * v[i] * v[j], gamma)
                        for j in range(2)) for i in range(2))
        assert s[0][1] == s[1][0]
        for i in range(2):
            for j in range(2):
                assert sum(s[k][i] * s[k][j] for k in range(2)) == int(i == j)
        matrices.append(s)
    assert set(totals) == {50}
    average_s = tuple(tuple(mean(s[i][j] for s in matrices) for j in range(2))
                      for i in range(2))
    optical_t = tuple(1 - average_s[i][i] ** 2 for i in range(2))
    average_widths = tuple(mean(w[i] for w in widths) for i in range(2))
    inelastic = mean(s[1][0] ** 2 for s in matrices)
    return (totals[0], average_widths, average_s, optical_t), inelastic


a, pa = measure(((5, 5), (5, -5)))
b, pb = measure(((1, 7), (1, -7), (7, 1), (7, -1)))
assert a == b
assert a[1] == (25, 25) and a[3] == (1, 1)
assert pa == 1 and pb == F(49, 625)
print('Each realization is exactly unitary and reciprocal, with two positive partial widths.')
print('Both ensembles: total width =', a[0], '; mean partial widths =', tuple(map(str, a[1])))
print('Both ensembles: mean S is the zero matrix; optical transmissions =', tuple(map(str, a[3])))
print('Mean channel-changing probability: A =', pa, '; B =', pb)
print('Exact absolute gap =', pa - pb, '; exact ratio A/B =', pa / pb)
