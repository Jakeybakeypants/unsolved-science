from fractions import Fraction as F

S0 = 2
S1 = (1, 3)
S2 = (0, 2, 4)


def check(weights):
    q = tuple(tuple(F(w, 32) for w in row) for row in weights)
    assert all(p > 0 for row in q for p in row)
    m1 = tuple(sum(row) for row in q)
    m2 = tuple(sum(q[i][j] for i in range(2)) for j in range(3))
    assert sum(m1) == 1
    assert sum(s * p for s, p in zip(S1, m1)) == S0
    for s, row in zip(S1, q):
        assert sum(t * p for t, p in zip(S2, row)) == s * sum(row)
    price = sum(q[i][j] * max(t - s - 1, 0)
                for i, s in enumerate(S1) for j, t in enumerate(S2))
    return m1, m2, price


a = check(((9, 6, 1), (3, 2, 11)))
b = check(((11, 2, 3), (1, 6, 9)))
assert a[:2] == b[:2] == ((F(1, 2), F(1, 2)), (F(3, 8), F(1, 4), F(3, 8)))
assert (a[2], b[2]) == (F(1, 16), F(3, 16))
print('Both strictly positive laws satisfy every martingale constraint at zero rates.')
for expiry, support, marginal in zip((1, 2), (S1, S2), a[:2]):
    print(f'Expiry {expiry}: shared support {support}, masses', tuple(map(str, marginal)))
print('Identical marginals imply identical time-zero European prices at both expiries, for every strike.')
print(f'Forward-start call prices: A={a[2]}, B={b[2]}; exact difference={b[2] - a[2]}.')