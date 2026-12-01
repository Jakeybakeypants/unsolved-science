from collections import Counter


def build_cohort(control_outcome_if_treated, treated_outcome_if_control):
    controls = [(0, int(i < 60), control_outcome_if_treated) for i in range(100)]
    treated = [(1, treated_outcome_if_control, int(i < 80)) for i in range(100)]
    return controls + treated


def observed_rows(cohort):
    return [(treatment, outcome_if_treated if treatment else outcome_if_control)
            for treatment, outcome_if_control, outcome_if_treated in cohort]


def causal_effect_points(cohort):
    return 100 * sum(y1 - y0 for _, y0, y1 in cohort) // len(cohort)


benefit_world = build_cohort(1, 0)
harm_world = build_cohort(0, 1)
observed = observed_rows(benefit_world)
assert observed == observed_rows(harm_world)
counts = Counter(observed)
assert counts == {(0, 0): 40, (0, 1): 60, (1, 0): 20, (1, 1): 80}
observed_effect = counts[1, 1] - counts[0, 1]
benefit_effect = causal_effect_points(benefit_world)
harm_effect = causal_effect_points(harm_world)
assert (observed_effect, benefit_effect, harm_effect) == (20, 60, -40)
print(f'Identical observed patient records in both worlds: {len(observed)}')
print(f'Observed independence rates: treated {counts[1, 1]}%, control {counts[0, 1]}%')
print(f'Observed risk difference: {observed_effect:+d} percentage points')
print(f'Compatible causal effects: {harm_effect:+d} to {benefit_effect:+d} percentage points')
print('The observed records alone cannot identify even the sign of the causal effect.')
