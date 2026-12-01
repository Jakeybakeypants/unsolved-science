from fractions import Fraction as F
from itertools import product


def bernoulli(p):
    return ((0, 1 - p), (1, p))


def joint(world, intervention=None):
    table = {(s, y): F(0) for s, y in product((0, 1), repeat=2)}
    if world == 'sensory_effect':
        for (natural_s, ps), (error, pe) in product(bernoulli(F(1, 2)), bernoulli(F(1, 5))):
            s = natural_s if intervention is None else intervention
            y = s ^ error
            table[s, y] += ps * pe
    elif world == 'shared_capacity':
        for (capacity, pc), (sensory_error, ps), (motor_error, py) in product(bernoulli(F(1, 2)), bernoulli(F(1, 10)), bernoulli(F(1, 8))):
            s = capacity ^ sensory_error if intervention is None else intervention
            y = capacity ^ motor_error
            table[s, y] += pc * ps * py
    else:
        raise ValueError(world)
    assert sum(table.values()) == 1
    return table


def brier(table, predictor):
    return sum(p * (predictor[s] - y)**2 for (s, y), p in table.items())


def success(world, intervention):
    return joint(world, intervention)[intervention, 1]


worlds = ('sensory_effect', 'shared_capacity')
a, b = (joint(world) for world in worlds)
assert a == b == {(0, 0): F(2, 5), (0, 1): F(1, 10), (1, 0): F(1, 10), (1, 1): F(2, 5)}
print('Identical observational P(S,Y) in both worlds:', {cell: str(p) for cell, p in a.items()})
baseline = {0: F(1, 2), 1: F(1, 2)}
predictor = {s: a[s, 1] / (a[s, 0] + a[s, 1]) for s in (0, 1)}
for world in worlds:
    table = joint(world)
    base, score = brier(table, baseline), brier(table, predictor)
    assert (base, score) == (F(1, 4), F(4, 25))
    print(f'{world}: population Brier loss {float(base):.2f} -> {float(score):.2f} ({float((base-score)/base):.0%} lower)')
    p0, p1 = (success(world, s) for s in (0, 1))
    print(f'{world}: success with feedback off={float(p0):.2f}, on={float(p1):.2f}; effect={float(p1-p0):+.2f}')
assert tuple(success(w, 1) - success(w, 0) for w in worlds) == (F(3, 5), F(0))
