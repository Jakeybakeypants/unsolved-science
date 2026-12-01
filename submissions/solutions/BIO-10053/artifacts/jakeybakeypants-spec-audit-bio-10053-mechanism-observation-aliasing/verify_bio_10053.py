from fractions import Fraction as F
from itertools import product


def observations(model):
    table = {(x, y): F(0) for x, y in product(range(2), repeat=2)}
    if model == 'direct':
        for x, flip in product(range(2), repeat=2):
            table[x, x ^ flip] += F(1, 2) * (F(1, 5) if flip else F(4, 5))
    else:
        for u, a, b in product(range(2), repeat=3):
            pa = F(1, 10) if a else F(9, 10)
            pb = F(1, 8) if b else F(7, 8)
            table[u ^ a, u ^ b] += F(1, 2) * pa * pb
    return table


def interventional_success(model, x):
    # Setting X replaces its assignment, leaving the other assignments intact.
    if model == 'direct':
        return sum((F(1, 5) if flip else F(4, 5)) * (x ^ flip) for flip in range(2))
    return sum(F(1, 2) * (F(1, 8) if b else F(7, 8)) * (u ^ b)
               for u, b in product(range(2), repeat=2))


a = observations('direct')
b = observations('common cause')
assert sum(a.values()) == sum(b.values()) == 1
assert all(p > 0 for p in a.values())
tv = sum(abs(a[k] - b[k]) for k in a) / 2
observed_gap = a[1, 1] / (a[1, 0] + a[1, 1]) - a[0, 1] / (a[0, 0] + a[0, 1])
print('Shared joint table in order (0,0), (0,1), (1,0), (1,1):', ', '.join(str(a[k]) for k in sorted(a)))
print(f'Observational total variation: {tv}; observed success gap: {observed_gap}')
effects = []
for model in ('direct', 'common cause'):
    p0, p1 = (interventional_success(model, x) for x in range(2))
    effects.append(p1 - p0)
    print(f'{model}: P(Y=1|do(X=0))={p0}; P(Y=1|do(X=1))={p1}; causal gap={p1-p0}')
assert tv == 0 and observed_gap == F(3, 5) and effects == [F(3, 5), F(0)]
print('Exact observational replication cannot distinguish the two mechanisms.')
