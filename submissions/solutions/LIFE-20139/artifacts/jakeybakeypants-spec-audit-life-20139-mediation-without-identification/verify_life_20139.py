from collections import defaultdict
from fractions import Fraction as F
from itertools import product


def joint(model, set_x=None, set_m=None):
    out = defaultdict(F)
    for x0, u, e in product((0, 1), repeat=3):
        weight = F(1, 2) * (F(1, 4) if u else F(3, 4))
        weight *= F(1, 8) if e else F(7, 8)
        x = x0 if set_x is None else set_x
        natural_m = x ^ u
        m = natural_m if set_m is None else set_m
        if model == 'mediated':
            y = m ^ e
        else:
            y = x ^ u ^ e
        out[x, m, y] += weight
    assert sum(out.values()) == 1
    return out


def tv(p, q):
    return sum(abs(p.get(k, 0) - q.get(k, 0)) for k in p.keys() | q.keys()) / 2


def risk(p):
    return sum(v for (_, _, y), v in p.items() if y == 1)


def observed_m_risk(p, m):
    mass = sum(v for (_, mm, _), v in p.items() if mm == m)
    return sum(v for (_, mm, y), v in p.items() if mm == m and y == 1) / mass


a, b = 'mediated', 'nonmediated'
p, q = joint(a), joint(b)
for label, left, right in [('observational', p, q)] + [
    (f'do(X={x})', joint(a, set_x=x), joint(b, set_x=x)) for x in (0, 1)
]:
    distance = tv(left, right)
    assert distance == 0
    print(f'{label}: full joint total variation = {distance}')

for model in (a, b):
    assoc = observed_m_risk(joint(model), 1) - observed_m_risk(joint(model), 0)
    total = risk(joint(model, set_x=1)) - risk(joint(model, set_x=0))
    mediator = risk(joint(model, set_m=1)) - risk(joint(model, set_m=0))
    assert assoc == F(3, 4) and total == F(3, 8)
    assert mediator == (F(3, 4) if model == a else 0)
    print(f'{model}: observed mediator risk difference = {assoc}; upstream causal risk difference = {total}; mediator causal risk difference = {mediator}')

print('The observational and upstream intervention evidence is identical, but the mediator causal effects differ by 75 percentage points.')
