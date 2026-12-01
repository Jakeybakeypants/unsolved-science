from fractions import Fraction as F


def joint_distribution(adoption, adaptation):
    joint = {}
    for governance in (0, 1):
        for outcome in (0, 1):
            probability = F(0)
            for readiness in (0, 1):
                p_adopt = adoption[readiness]
                p_adapt = adaptation[readiness][governance]
                probability += (
                    F(1, 2)
                    * (p_adopt if governance else 1 - p_adopt)
                    * (p_adapt if outcome else 1 - p_adapt)
                )
            joint[governance, outcome] = probability
    return joint


def intervention_effect(adaptation):
    return sum((under_adoption - without_adoption) / 2
               for without_adoption, under_adoption in adaptation)


random_adoption = (F(1, 2), F(1, 2))
readiness_based_adoption = (F(1, 5), F(4, 5))
beneficial = ((F(13, 50), F(16, 25)),) * 2
harmful = ((F(1, 10), F(0)), (F(9, 10), F(4, 5)))

first = joint_distribution(random_adoption, beneficial)
second = joint_distribution(readiness_based_adoption, harmful)
total_variation = sum(abs(first[cell] - second[cell]) for cell in first) / 2
association = (
    first[1, 1] / (first[1, 0] + first[1, 1])
    - first[0, 1] / (first[0, 0] + first[0, 1])
)
positive_effect = intervention_effect(beneficial)
negative_effect = intervention_effect(harmful)
assert total_variation == 0
assert association == positive_effect == F(19, 50)
assert negative_effect == -F(1, 10)

for cell, probability in first.items():
    print(f'P(governance={cell[0]}, adaptation={cell[1]}) = {probability}')
print(f'Total variation between observable distributions: {total_variation}')
print(f'Observed adoption contrast in both models: {float(100 * association):+.1f} percentage points')
print(f'Intervention effect under randomized adoption: {float(100 * positive_effect):+.1f} percentage points')
print(f'Intervention effect under readiness-based adoption: {float(100 * negative_effect):+.1f} percentage points')
