from fractions import Fraction as F


def observational_law(adoption, outcome):
    joint = {}
    for a in (0, 1):
        for y in (0, 1):
            joint[a, y] = sum(
                F(1, 2)
                * (adoption[u] if a else 1 - adoption[u])
                * (outcome[u][a] if y else 1 - outcome[u][a])
                for u in (0, 1)
            )
    return joint


def intervention_effect(outcome):
    return sum(F(1, 2) * (treated - untreated) for untreated, treated in outcome)


# U is an unobserved binary baseline factor with equal group weights.
# A is adoption and Y is a favorable binary social outcome.
randomized_adoption = (F(1, 2), F(1, 2))
randomized_outcome = ((F(1, 4), F(3, 4)),) * 2
selected_adoption = (F(1, 8), F(7, 8))
selected_outcome = ((F(7, 48), F(1, 48)), (F(47, 48), F(41, 48)))

first = observational_law(randomized_adoption, randomized_outcome)
second = observational_law(selected_adoption, selected_outcome)
distance = sum(abs(first[key] - second[key]) for key in first) / 2
association = first[1, 1] / (first[1, 0] + first[1, 1]) - first[0, 1] / (first[0, 0] + first[0, 1])
first_effect = intervention_effect(randomized_outcome)
second_effect = intervention_effect(selected_outcome)

assert all(0 < p < 1 for p in selected_adoption)
assert sum(first.values()) == sum(second.values()) == 1
assert distance == 0
assert association == first_effect == F(1, 2)
assert second_effect == -F(1, 8)
print('Shared joint probabilities for (adoption, outcome):')
for key, value in sorted(first.items()):
    print(f'  {key}: {value}')
print(f'Observational total variation distance: {distance}')
print(f'Observed outcome difference in both models: {association:+.1%}')
print(f'Causal risk difference under randomized adoption: {first_effect:+.1%}')
print(f'Causal risk difference under selected adoption: {second_effect:+.1%}')
print(f'Causal effects differ by {100 * (first_effect - second_effect):.1f} percentage points.')
