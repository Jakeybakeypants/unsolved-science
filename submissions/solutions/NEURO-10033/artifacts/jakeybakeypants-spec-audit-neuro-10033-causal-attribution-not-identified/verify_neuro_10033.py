from fractions import Fraction
from itertools import product

# Enumerate eight equally likely draws of genotype G and latent inputs U, V.
draws = list(product((-1, 1), repeat=3))

def mean(values):
    return Fraction(sum(values), len(values))

def observed(model):
    return [(g, g + u, model(g, g + u, u, v)) for g, u, v in draws]

def model_a(g, e, u, v):
    return g + e + v

def model_b(g, e, u, v):
    return 2*g + u + v

rows = observed(model_a)
assert rows == observed(model_b)

def moment(i, j):
    return mean([row[i]*row[j] for row in rows])

assert all(mean(list(column)) == 0 for column in zip(*rows))
gg, ge, ee = moment(0, 0), moment(0, 1), moment(1, 1)
gy, ey, yy = moment(0, 2), moment(1, 2), moment(2, 2)
beta_e = (gg*ey - ge*gy) / (gg*ee - ge**2)
beta_g = (ee*gy - ge*ey) / (gg*ee - ge**2)
r2 = (beta_g*gy + beta_e*ey) / yy

def intervention_effect(model):
    return mean([model(g, 1, u, v) - model(g, 0, u, v) for g, u, v in draws])

a, b = intervention_effect(model_a), intervention_effect(model_b)
assert (beta_e, r2, a, b) == (1, Fraction(5, 6), 1, 0)
print(f'Identical observable triples on all {len(rows)} equally likely draws.')
print(f'Both models: adjusted exposure coefficient = {beta_e}; R^2 = {r2}.')
print(f'Mean outcome change under do(E=1) versus do(E=0): A = {a}; B = {b}.')
