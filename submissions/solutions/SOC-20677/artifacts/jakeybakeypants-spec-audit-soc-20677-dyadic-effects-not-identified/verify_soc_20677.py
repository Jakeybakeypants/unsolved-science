from collections import Counter
from fractions import Fraction as F
from itertools import product


def bit_weight(bits, probabilities):
    weight = F(1)
    for bit, p in zip(bits, probabilities):
        weight *= p if bit else 1 - p
    return weight


def direct(force_a=None):
    law = Counter()
    probabilities = (F(1, 2), F(1, 2), F(7, 32), F(7, 32))
    for bits in product((0, 1), repeat=4):
        a, b, noise_a, noise_b = bits
        if force_a is not None:
            a = force_a
        law[a, b, b ^ noise_a, a ^ noise_b] += bit_weight(bits, probabilities)
    return law


def latent(force_a=None):
    law = Counter()
    probabilities = (F(1, 2),) * 2 + (F(1, 8),) * 4
    for bits in product((0, 1), repeat=6):
        ua, ub, ea, eb, fa, fb = bits
        a, b = ua ^ ea, ub ^ eb
        if force_a is not None:
            a = force_a
        law[a, b, ub ^ fa, ua ^ fb] += bit_weight(bits, probabilities)
    return law


def risk(law, baseline=None):
    selected = [(row, p) for row, p in law.items()
                if baseline is None or row[0] == baseline]
    return sum(p for row, p in selected if row[3] == 1) / sum(p for row, p in selected)


p, q = direct(), latent()
assert sum(p.values()) == sum(q.values()) == 1
assert len(p) == len(q) == 16 and min(p.values()) > 0
assert p == q
tv = sum(abs(p[row] - q[row]) for row in p) / 2
observed = risk(p, 1) - risk(p, 0)
assert observed == risk(q, 1) - risk(q, 0) == F(9, 16)
print(f'Positive-probability observational cells: {len(p)} of 16')
print(f'Exact observational total variation: {tv}')
print(f'Observational partner risk difference in both models: {observed}')
for name, model, expected in [('direct', direct, F(9, 16)), ('latent', latent, F(0))]:
    low, high = risk(model(0)), risk(model(1))
    assert high - low == expected
    print(f'{name}: intervention risks at 0 and 1 = {low}, {high}; causal risk difference = {high - low}')
