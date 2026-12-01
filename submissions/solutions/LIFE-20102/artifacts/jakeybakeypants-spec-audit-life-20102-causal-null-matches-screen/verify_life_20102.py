from fractions import Fraction as F
from itertools import product


def observational_table(model):
    table = {(x, y): F(0) for x, y in product(range(2), repeat=2)}
    if model == 'effect':
        for x, flip in product(range(2), repeat=2):
            table[x, x ^ flip] += F(1, 2) * F((25, 7)[flip], 32)
    else:
        for env, x_flip, y_flip in product(range(2), repeat=3):
            table[env ^ x_flip, env ^ y_flip] += (
                F(1, 2) * F((7, 1)[x_flip], 8) * F((7, 1)[y_flip], 8)
            )
    return table


def intervention_risk(model, x):
    if model == 'effect':
        return sum(F((25, 7)[flip], 32) for flip in range(2) if x ^ flip)
    return sum(
        F(1, 2) * F((7, 1)[flip], 8)
        for env, flip in product(range(2), repeat=2) if env ^ flip
    )


effect = observational_table('effect')
null = observational_table('null')
assert sum(effect.values()) == sum(null.values()) == 1
assert effect == null
print('Synthetic observations: X = microbial state, Y = host physiological endpoint')
print('Joint probabilities in order 00, 01, 10, 11:', ', '.join(map(str, effect.values())))
print('Total variation distance:', sum(abs(effect[k] - null[k]) for k in effect) / 2)
for model, table in [('effect', effect), ('null', null)]:
    pred = {x: table[x, 1] / (table[x, 0] + table[x, 1]) for x in range(2)}
    accuracy = sum(p for (x, y), p in table.items() if int(pred[x] > F(1, 2)) == y)
    brier = sum(p * (pred[x] - y) ** 2 for (x, y), p in table.items())
    risks = [intervention_risk(model, x) for x in range(2)]
    print(f'{model}: accuracy={accuracy}, Brier={brier}, risks under do(X=0), do(X=1)={risks[0]}, {risks[1]}, risk difference={risks[1] - risks[0]}')
assert intervention_risk('effect', 1) - intervention_risk('effect', 0) == F(9, 16)
assert intervention_risk('null', 1) - intervention_risk('null', 0) == 0
