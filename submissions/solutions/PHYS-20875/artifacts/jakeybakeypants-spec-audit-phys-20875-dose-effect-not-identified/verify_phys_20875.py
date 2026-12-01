from fractions import Fraction as F
from itertools import product
from random import Random


def joint(exposure, risk):
    table = {(d, y): F(0) for d, y in product(range(2), repeat=2)}
    for u, d, y in product(range(2), repeat=3):
        p_d = exposure[u] if d else 1 - exposure[u]
        p_y = risk[u][d] if y else 1 - risk[u][d]
        table[d, y] += F(1, 2) * p_d * p_y
    return table


def causal_rd(risk):
    return sum(row[1] - row[0] for row in risk) / 2


causal = ((F(36, 1000), F(84, 1000)),) * 2
confounded = ((F(2, 100),) * 2, (F(10, 100),) * 2)
p = joint((F(1, 2), F(1, 2)), causal)
q = joint((F(1, 5), F(4, 5)), confounded)
assert p == q and sum(p.values()) == 1
assert causal_rd(causal) == F(48, 1000) and causal_rd(confounded) == 0

marginal = sum(p[d, 1] for d in range(2))
baseline = (marginal,) * 2
candidate = (F(36, 1000), F(84, 1000))
assert all(candidate[d] == p[d, 1] / (p[d, 0] + p[d, 1]) for d in range(2))


def brier(table, pred):
    return sum(w * (pred[d] - y) ** 2 for (d, y), w in table.items())


base_score = brier(p, baseline)
candidate_score = brier(p, candidate)
assert base_score - candidate_score == F(576, 1000000)
assert candidate_score == brier(q, candidate)


def sample(table):
    cells = tuple(table)
    weights = [int(1000 * table[cell]) for cell in cells]
    assert all(F(w, 1000) == table[cell] for cell, w in zip(cells, weights))
    rng = Random(20875)
    return rng.choices(cells, weights=weights, k=20000)


observations = sample(p)
assert observations == sample(q)


def sample_brier(pred):
    return sum((float(pred[d]) - y) ** 2 for d, y in observations) / len(observations)


sample_base, sample_candidate = map(sample_brier, (baseline, candidate))
assert sample_candidate < sample_base
print('Exact observational joint masses:', {cell: str(w) for cell, w in p.items()})
print(f'Population Brier: baseline={float(base_score):.6f}, candidate={float(candidate_score):.6f}, gain={float(base_score - candidate_score):.6f}')
print(f'Identical fixed-seed samples: n={len(observations)}, baseline Brier={sample_base:.6f}, candidate Brier={sample_candidate:.6f}')
print(f'Interventional risk difference: causal world={float(causal_rd(causal)):.3%}, confounded world={float(causal_rd(confounded)):.3%}')
