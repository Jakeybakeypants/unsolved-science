from collections import Counter
from fractions import Fraction
from itertools import product

STATES = tuple(product(range(2), range(8), range(8)))


def causal(u, a, b, intervention=None):
    g = u if intervention is None else intervention
    y = g ^ int(8 * a + b < 14)
    return g, y


def confounded(u, a, b, intervention=None):
    g = u ^ int(a == 0) if intervention is None else intervention
    y = u ^ int(b == 0)
    return g, y


def joint(model):
    return Counter(model(*state) for state in STATES)


def risk(model, g):
    return Fraction(sum(model(*state, intervention=g)[1] for state in STATES), len(STATES))


def brier(counts, forecast):
    return sum(n * (forecast[g] - y) ** 2 for (g, y), n in counts.items()) / len(STATES)


a = joint(causal)
b = joint(confounded)
assert a == b and len(a) == 4 and min(a.values()) > 0
print('Exact joint counts (G, Y), identical in both models:', sorted(a.items()))
forecast = {g: Fraction(a[g, 1], a[g, 0] + a[g, 1]) for g in range(2)}
baseline = {g: Fraction(1, 2) for g in range(2)}
scores = [brier(table, forecast) for table in (a, b)]
base_scores = [brier(table, baseline) for table in (a, b)]
assert scores == [Fraction(175, 1024)] * 2
assert base_scores == [Fraction(1, 4)] * 2
print('Population Brier loss in both models:', scores[0], 'vs illustrative baseline:', base_scores[0])
print('Absolute Brier improvement in both models:', base_scores[0] - scores[0])
for model, expected in ((causal, Fraction(9, 16)), (confounded, Fraction(0))):
    r0, r1 = risk(model, 0), risk(model, 1)
    assert r1 - r0 == expected
    print(model.__name__, 'P(Y=1 | do(G=0)):', r0, 'P(Y=1 | do(G=1)):', r1, 'causal risk difference:', r1 - r0)
