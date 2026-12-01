from fractions import Fraction as F
from itertools import product


def joint(model, set_x=None):
    table = {(x, y): F(0) for x, y in product(range(2), repeat=2)}
    if model == 'direct':
        for baseline_x, flip_y in product(range(2), repeat=2):
            x = baseline_x if set_x is None else set_x
            y = x ^ flip_y
            table[x, y] += F(1, 2) * (F(3, 8) if flip_y else F(5, 8))
    elif model == 'shared':
        for cue, flip_x, flip_y in product(range(2), repeat=3):
            x = (cue ^ flip_x) if set_x is None else set_x
            y = cue ^ flip_y
            table[x, y] += F(1, 2) * (F(1, 4) if flip_x else F(3, 4)) * (F(1, 4) if flip_y else F(3, 4))
    else:
        raise ValueError(model)
    assert sum(table.values()) == 1
    return table


def effect(model):
    return joint(model, 1)[1, 1] - joint(model, 0)[0, 1]


direct = joint('direct')
shared = joint('shared')
assert direct == shared and all(p > 0 for p in direct.values())
tv = sum(abs(direct[k] - shared[k]) for k in direct) / 2
agreement = direct[0, 0] + direct[1, 1]
association = direct[1, 1] / (direct[1, 0] + direct[1, 1]) - direct[0, 1] / (direct[0, 0] + direct[0, 1])
assert (tv, agreement, association) == (0, F(5, 8), F(1, 4))
assert (effect('direct'), effect('shared')) == (F(1, 4), F(0))
print('Shared observational law for (00, 01, 10, 11):', ', '.join(str(p) for p in direct.values()))
print('Observational total variation:', tv)
print('Agreement:', agreement, '| Observational conditional contrast:', association)
for model in ('direct', 'shared'):
    print(model, '| P(Y=1 | do(X=1)):', joint(model, 1)[1, 1], '| P(Y=1 | do(X=0)):', joint(model, 0)[0, 1], '| Causal contrast:', effect(model))
print('Exact observational agreement does not identify the interpersonal effect.')
