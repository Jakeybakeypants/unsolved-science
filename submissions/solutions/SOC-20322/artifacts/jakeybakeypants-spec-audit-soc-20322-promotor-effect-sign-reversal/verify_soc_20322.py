from fractions import Fraction as F

# A: initiative receives a designated promotor. Y: initiative adopts the innovation.
# U: a binary context variable with equal prevalence in both models.
# Each model gives P(A=1 | U), then P(Y=1 | A, U) indexed by A and U.
models = {
    'random assignment': ((F(1, 2), F(1, 2)), ((F(32, 100), F(32, 100)), (F(58, 100), F(58, 100)))),
    'selection on latent readiness': ((F(1, 5), F(4, 5)), ((F(1, 5), F(4, 5)), (F(1, 10), F(7, 10)))),
}


def joint(propensity, risk):
    return {
        (a, y): sum(
            F(1, 2) * (propensity[u] if a else 1 - propensity[u])
            * (risk[a][u] if y else 1 - risk[a][u])
            for u in (0, 1)
        )
        for a in (0, 1) for y in (0, 1)
    }


observed = []
effects = []
for name, (propensity, risk) in models.items():
    table = joint(propensity, risk)
    rates = [table[a, 1] / (table[a, 0] + table[a, 1]) for a in (0, 1)]
    intervention_rates = [sum(risk[a]) / 2 for a in (0, 1)]
    effect = intervention_rates[1] - intervention_rates[0]
    observed.append(table)
    effects.append(effect)
    print(f'{name}: observed adoption rates {float(rates[0]):.2f}, {float(rates[1]):.2f}; observed gap {float(rates[1] - rates[0]):+.2f}')
    print(f'{name}: intervention adoption rates {float(intervention_rates[0]):.2f}, {float(intervention_rates[1]):.2f}; causal effect {float(effect):+.2f}')

assert observed[0] == observed[1] == {(0, 0): F(34, 100), (0, 1): F(16, 100), (1, 0): F(21, 100), (1, 1): F(29, 100)}
assert effects == [F(26, 100), F(-10, 100)]
print('Exact equality of all four observed cell probabilities: 0.34, 0.16, 0.21, 0.29 in (A,Y) order (0,0), (0,1), (1,0), (1,1).')
print(f'Causal effects differ by {100 * float(effects[0] - effects[1]):.0f} percentage points and have opposite signs.')
