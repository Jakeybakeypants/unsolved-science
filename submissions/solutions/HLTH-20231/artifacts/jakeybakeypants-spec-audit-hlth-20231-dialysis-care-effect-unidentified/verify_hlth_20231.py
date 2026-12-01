from fractions import Fraction as F

# U is unrecorded baseline severity. A indexes two hypothetical care
# strategies. Y is a binary adverse outcome. All numbers are synthetic.
p_u = (F(1, 2), F(1, 2))
p_a1 = (F(1, 5), F(4, 5))

# Rows index A, columns index U. Entries are outcome risks under intervention.
worlds = {
    'benefit': ((F(2, 5), F(2, 5)), (F(1, 5), F(1, 5))),
    'harm': ((F(49, 100), F(4, 100)), (F(80, 100), F(5, 100))),
}


def observed_law(risks):
    return {
        (a, y): sum(
            p_u[u] * (p_a1[u] if a else 1 - p_a1[u])
            * (risks[a][u] if y else 1 - risks[a][u])
            for u in (0, 1)
        )
        for a in (0, 1) for y in (0, 1)
    }


def intervention_effect(risks):
    return sum(p_u[u] * (risks[1][u] - risks[0][u]) for u in (0, 1))


def brier(law, forecast):
    return sum(p * (forecast[a] - y) ** 2 for (a, y), p in law.items())


laws = {name: observed_law(risks) for name, risks in worlds.items()}
assert laws['benefit'] == laws['harm']
law = laws['benefit']
pooled = sum(p for (a, y), p in law.items() if y == 1)
conditional = {a: law[a, 1] / (law[a, 0] + law[a, 1]) for a in (0, 1)}
base_loss = brier(law, {0: pooled, 1: pooled})
model_loss = brier(law, conditional)
effects = {name: intervention_effect(risks) for name, risks in worlds.items()}
assert (base_loss, model_loss) == (F(21, 100), F(20, 100))
assert effects == {'benefit': -F(1, 5), 'harm': F(4, 25)}
minimax_error = abs(effects['harm'] - effects['benefit']) / 2
assert minimax_error == F(9, 50)
print('Both worlds have exactly the same observed P(A,Y):')
for (a, y), p in law.items():
    print(f'  P(A={a}, Y={y}) = {p}')
print(f'Brier loss in either world: pooled baseline {float(base_loss):.3f}; care-conditional forecast {float(model_loss):.3f}')
print(f'Observed adverse-outcome risk difference: {100 * float(conditional[1] - conditional[0]):+.1f} percentage points')
for name, effect in effects.items():
    print(f'{name}: intervention risk difference = {100 * float(effect):+.1f} percentage points')
print(f'Any single effect estimate based on the shared observed law errs by at least {100 * float(minimax_error):.1f} percentage points in one world.')
