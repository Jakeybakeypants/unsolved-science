from collections import Counter
from fractions import Fraction


def build_cohort(deaths_under_observation, deaths_under_enucleation):
    return [
        (arm, int(i < deaths_under_observation[arm]), int(i < deaths_under_enucleation[arm]))
        for arm in (0, 1)
        for i in range(500)
    ]


def observed_rows(cohort):
    return [(arm, (under_observation, under_enucleation)[arm])
            for arm, under_observation, under_enucleation in cohort]


def causal_risk_difference(cohort):
    return Fraction(sum(enucleation - observation
                        for _, observation, enucleation in cohort), len(cohort))


benefit = build_cohort((100, 300), (50, 200))
harm = build_cohort((100, 50), (300, 200))
observed = observed_rows(benefit)
assert observed == observed_rows(harm)
counts = Counter(observed)
assert counts == {(0, 0): 400, (0, 1): 100, (1, 0): 300, (1, 1): 200}
crude_difference = Fraction(counts[1, 1] - counts[0, 1], 500)
effects = [causal_risk_difference(cohort) for cohort in (benefit, harm)]
assert crude_difference == Fraction(1, 5)
assert effects == [Fraction(-15, 100), Fraction(35, 100)]
print(f'Identical observed records: {len(observed)}')
print('Observed mortality: 100/500 with observation, 200/500 with enucleation')
print(f'Crude mortality difference (enucleation minus observation): {100 * float(crude_difference):+.0f} percentage points')
for label, effect in zip(('A', 'B'), effects):
    print(f'World {label} causal mortality difference: {100 * float(effect):+.0f} percentage points')
