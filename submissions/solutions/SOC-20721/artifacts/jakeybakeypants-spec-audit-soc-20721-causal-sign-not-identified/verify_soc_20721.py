from fractions import Fraction as F


def observational_table(uptake, success):
    table = {}
    for a in (0, 1):
        for y in (0, 1):
            total = F(0)
            for u in (0, 1):
                pa = uptake[u] if a else 1 - uptake[u]
                py = success[u][a] if y else 1 - success[u][a]
                total += F(1, 2) * pa * py
            table[a, y] = total
    return table


def interventional_rates(success):
    return tuple(sum(success[u][a] for u in (0, 1)) / 2 for a in (0, 1))


randomized = ((F(1, 2), F(1, 2)), ((F(1, 4), F(3, 4)), (F(1, 4), F(3, 4))))
selected = ((F(1, 10), F(9, 10)), ((F(7, 40), F(3, 40)), (F(37, 40), F(33, 40))))
left, right = (observational_table(*world) for world in (randomized, selected))
assert left == right
risk = {a: left[a, 1] / (left[a, 0] + left[a, 1]) for a in (0, 1)}
accuracy = sum(left[a, a] for a in (0, 1))
brier = sum(p * (risk[a] - y) ** 2 for (a, y), p in left.items())
assert (accuracy, brier) == (F(3, 4), F(3, 16))
print('A = practice adoption, Y = firm success, U = latent firm capability')
print('Identical joint probabilities in both models:', {cell: str(p) for cell, p in left.items()})
print(f'Both models: observational lift = {float(risk[1] - risk[0]):+.2f}; population accuracy = {float(accuracy):.2f}; Brier loss = {float(brier):.4f}')
effects = []
for label, world in [('randomized adoption', randomized), ('capability-selected adoption', selected)]:
    no_adopt, adopt = interventional_rates(world[1])
    effect = adopt - no_adopt
    effects.append(effect)
    decision = 'adopt' if effect > 0 else 'do not adopt'
    print(f'{label}: do(A=0) success = {float(no_adopt):.2f}; do(A=1) success = {float(adopt):.2f}; causal effect = {float(effect):+.2f}; decision at zero adoption cost: {decision}')
assert effects == [F(1, 2), F(-1, 10)]
print('Exact equality of the observable laws means no independent observational holdout of adoption and success can distinguish these models.')