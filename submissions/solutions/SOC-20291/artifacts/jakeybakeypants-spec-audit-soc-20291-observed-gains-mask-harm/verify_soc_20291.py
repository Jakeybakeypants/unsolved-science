from collections import Counter
from fractions import Fraction


def expand(groups):
    return [(t, y0, y1) for t, y0, y1, n in groups for _ in range(n)]


def observed(rows):
    return Counter((t, y1 if t else y0) for t, y0, y1 in rows)


def effect(rows):
    return Fraction(sum(y1 - y0 for _, y0, y1 in rows), len(rows))


# Each group is (protocol used, outcome under usual practice,
# outcome under the new protocol, number of teams).
beneficial = expand([
    (0, 1, 1, 15), (0, 0, 1, 20), (0, 0, 0, 15),
    (1, 1, 1, 15), (1, 0, 1, 20), (1, 0, 0, 15),
])
harmful = expand([
    (0, 1, 1, 5), (0, 1, 0, 10), (0, 0, 0, 35),
    (1, 1, 1, 35), (1, 1, 0, 10), (1, 0, 0, 5),
])
counts = observed(beneficial)
assert counts == observed(harmful)
assert counts == {(0, 0): 35, (0, 1): 15, (1, 0): 15, (1, 1): 35}
for rows in (beneficial, harmful):
    types = [{(y0, y1) for a, y0, y1 in rows if a == t} for t in (0, 1)]
    assert types[0] == types[1]

n = sum(counts.values())
n0 = counts[0, 0] + counts[0, 1]
n1 = counts[1, 0] + counts[1, 1]
s0, s1 = counts[0, 1], counts[1, 1]
rates = {0: Fraction(s0, n0), 1: Fraction(s1, n1)}
brier = sum(k * (rates[t] - y) ** 2 for (t, y), k in counts.items()) / n

# Independently enumerate all possible totals of the missing binary
# protocol outcomes among controls and usual-practice outcomes among users.
identified = {Fraction(s1 + u - s0 - v, n)
              for u in range(n0 + 1) for v in range(n1 + 1)}
assert rates[1] - rates[0] == Fraction(2, 5)
assert brier == Fraction(21, 100)
assert effect(beneficial) == Fraction(2, 5)
assert effect(harmful) == Fraction(-1, 5)
assert (min(identified), max(identified)) == (Fraction(-3, 10), Fraction(7, 10))
print(f'Both worlds: {n} teams, {rates[1]:.0%} success with protocol vs {rates[0]:.0%} under usual practice')
print(f'Both worlds: observed difference {rates[1] - rates[0]:+.1%}; exact observed-rate fit; Brier {brier:.2f}')
print(f'True average protocol effects: {effect(beneficial):+.1%} vs {effect(harmful):+.1%}')
print(f'Sharp effect bounds from the observed data alone: [{min(identified):+.1%}, {max(identified):+.1%}]')
