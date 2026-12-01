from fractions import Fraction as F

# A is governance policy adoption. Y is a favorable firm outcome.
# U is an unobserved firm characteristic. Each stratum has mass one half.
# Adoption probabilities in the two strata are 10% and 90%.
adoption = (F(1, 10), F(9, 10))


def joint_table(outcome):
    return {
        (a, y): sum(
            F(1, 2)
            * (p if a else 1 - p)
            * (outcome[u][a] if y else 1 - outcome[u][a])
            for u, p in enumerate(adoption)
        )
        for a in (0, 1)
        for y in (0, 1)
    }


def intervention_effect(outcome):
    return sum(F(1, 2) * (treated - control) for control, treated in outcome)


benefit = ((F(1, 4), F(3, 4)), (F(1, 4), F(3, 4)))
harm = ((F(7, 40), F(3, 40)), (F(37, 40), F(33, 40)))
observed = joint_table(benefit)
assert observed == joint_table(harm)
assert tuple(observed.values()) == (F(3, 8), F(1, 8), F(1, 8), F(3, 8))
rates = {a: observed[a, 1] / (observed[a, 0] + observed[a, 1]) for a in (0, 1)}
brier = sum(mass * (rates[a] - y) ** 2 for (a, y), mass in observed.items())
assert brier == F(3, 16)
assert intervention_effect(benefit) == F(1, 2)
assert intervention_effect(harm) == -F(1, 10)
print('Both worlds have the same observed joint table:')
for (a, y), mass in observed.items():
    print(f'  P(A={a}, Y={y}) = {mass}')
print(f'Observed risk difference in both worlds: {100 * float(rates[1] - rates[0]):+.0f} percentage points')
print(f'Population Brier score of the calibrated observational predictor in both worlds: {float(brier):.4f}')
for label, outcome in (('Benefit world', benefit), ('Harm world', harm)):
    effect = intervention_effect(outcome)
    print(f'{label} mean intervention effect: {100 * float(effect):+.0f} percentage points')
