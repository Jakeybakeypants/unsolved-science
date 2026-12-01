from fractions import Fraction as F

# Rows are fit and frail strata. Columns are standard care and treatment.
# The strata are equally common, but treatment is assigned at different rates.
assignment = (F(9, 10), F(1, 10))
benefit = ((F(150, 200), F(170, 200)), (F(50, 200), F(70, 200)))
harm = ((F(195, 200), F(175, 200)), (F(45, 200), F(25, 200)))


def observed_counts(world):
    counts = {}
    for a in (0, 1):
        for y in (0, 1):
            mass = sum(
                F(1, 2) * (p if a else 1 - p) * (row[a] if y else 1 - row[a])
                for p, row in zip(assignment, world)
            )
            count = 4000 * mass
            assert count.denominator == 1
            counts[a, y] = int(count)
    return counts


def policy_values(world):
    return tuple(sum(row[a] for row in world) / 2 for a in (0, 1))


table = observed_counts(benefit)
assert table == observed_counts(harm)
assert sum(table.values()) == 4000
pred = {a: F(table[a, 1], table[a, 0] + table[a, 1]) for a in (0, 1)}
base = F(table[0, 1] + table[1, 1], 4000)


def brier(predictions):
    return sum(F(n, 4000) * (predictions[a] - y) ** 2 for (a, y), n in table.items())


model_score = brier(pred)
base_score = brier({0: base, 1: base})
assert pred == {0: F(3, 10), 1: F(4, 5)}
assert model_score == F(185, 1000) < base_score == F(2475, 10000)
print('Identical observed counts (treatment, survival):', table)
print(f'Observed survival: standard care {float(pred[0]):.0%}; treatment {float(pred[1]):.0%}')
print(f'Brier loss: treatment-conditioned {float(model_score):.4f}; best constant {float(base_score):.4f}; improvement {float(base_score - model_score):.4f}')
choice = max(pred, key=pred.get)
effects = []
for name, world in [('benefit', benefit), ('harm', harm)]:
    values = policy_values(world)
    effect = values[1] - values[0]
    effects.append(effect)
    regret = max(values) - values[choice]
    print(f'{name}: survival if all receive standard care {float(values[0]):.1%}, if all receive treatment {float(values[1]):.1%}; treatment effect {100 * float(effect):+.1f} percentage points; regret from choosing by observed survival {100 * float(regret):.1f} percentage points')
assert effects == [F(1, 10), -F(1, 10)]
assert max(policy_values(harm)) - policy_values(harm)[choice] == F(1, 10)
