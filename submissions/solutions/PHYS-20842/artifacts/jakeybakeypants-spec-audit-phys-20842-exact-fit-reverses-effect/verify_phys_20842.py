from fractions import Fraction as F
from itertools import product

# X: detected polar cap flow channel. Y: later disturbance indicator.
# U: unobserved upstream driving state. All probabilities are exact.
BITS = (0, 1)
CELLS = tuple(product(BITS, repeat=2))


def bernoulli(p, value):
    return p if value else 1 - p


def joint(channel, disturbance):
    return {
        (x, y): sum(
            F(1, 2) * bernoulli(channel[u], x)
            * bernoulli(disturbance[u][x], y)
            for u in BITS
        )
        for x, y in CELLS
    }


def observational_contrast(table):
    return table[1, 1] / (table[1, 0] + table[1, 1]) - table[0, 1] / (table[0, 0] + table[0, 1])


def intervention_contrast(disturbance):
    return sum(F(1, 2) * (disturbance[u][1] - disturbance[u][0]) for u in BITS)


channel_a = (F(1, 2), F(1, 2))
response_a = ((F(1, 4), F(3, 4)),) * 2
channel_b = (F(1, 8), F(7, 8))
response_b = ((F(5, 32), F(3, 32)), (F(29, 32), F(27, 32)))

# An exact population target, not rounded data or output from a deployed adapter.
target = dict(zip(CELLS, (F(3, 8), F(1, 8), F(1, 8), F(3, 8))))
for label, channel, response, expected_effect in (
    ('A', channel_a, response_a, F(1, 2)),
    ('B', channel_b, response_b, -F(1, 16)),
):
    assert all(0 < p < 1 for p in channel)
    assert all(0 < p < 1 for row in response for p in row)
    table = joint(channel, response)
    error = max(abs(table[cell] - target[cell]) for cell in CELLS)
    association = observational_contrast(table)
    effect = intervention_contrast(response)
    assert error == 0 and association == F(1, 2) and effect == expected_effect
    print(f'Model {label}: exact max cell error = {error}; observed risk difference = {association}; causal risk difference = {effect}')

assert joint(channel_a, response_a) == joint(channel_b, response_b)
assert intervention_contrast(response_a) - intervention_contrast(response_b) == F(9, 16)
print('Identical full observable distributions; causal effects have opposite signs and differ by 9/16.')