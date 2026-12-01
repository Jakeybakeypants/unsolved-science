from fractions import Fraction as F
from itertools import product


def joint(model, set_g=None, set_b=None):
    p_u, p_v = (F(0), F(1, 4)) if model == 'direct' else (F(1, 8), F(1, 6))
    table = {(b, w): F(0) for b, w in product((0, 1), repeat=2)}
    for c, u, v in product((0, 1), repeat=3):
        weight = F(1, 2) * (p_u if u else 1 - p_u) * (p_v if v else 1 - p_v)
        g = (c ^ u) if set_g is None else set_g
        b = g if set_b is None else set_b
        w = (b if model == 'direct' else c) ^ v
        table[b, w] += weight
    return table


def mean_b(table):
    return sum(b * p for (b, w), p in table.items())


def mean_w(table):
    return sum(w * p for (b, w), p in table.items())


models = ('direct', 'confounded')
observed = [joint(m) for m in models]
assert observed[0] == observed[1]
assert all(p > 0 for p in observed[0].values())
table = observed[0]
assoc = [table[b, 1] / (table[b, 0] + table[b, 1]) for b in (0, 1)]
print('Shared observational P(B,W):', ', '.join(f'{key}={p}' for key, p in table.items()))
print('Shared observational fitness contrast:', assoc[1] - assoc[0])
lab = [[mean_b(joint(m, set_g=g)) for g in (0, 1)] for m in models]
assert lab[0] == lab[1] == [0, 1]
print('Shared developmental test E[B | do(G=g)], g=0,1:', ', '.join(map(str, lab[0])))
effects = []
for model in models:
    fitness = [mean_w(joint(model, set_b=b)) for b in (0, 1)]
    effects.append(fitness[1] - fitness[0])
    print(f'{model}: E[W | do(B=0)]={fitness[0]}, E[W | do(B=1)]={fitness[1]}, causal fitness contrast={effects[-1]}')
assert effects == [F(1, 2), F(0)]
