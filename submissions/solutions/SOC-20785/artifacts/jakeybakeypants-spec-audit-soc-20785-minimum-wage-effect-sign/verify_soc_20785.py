from fractions import Fraction


cohort_size = 1000
exposed = (750, 750, 720)
comparison = (750, 750, 740)


def percentage_points(count_difference):
    return Fraction(100 * count_difference, cohort_size)


def difference_in_differences(start, end):
    exposed_change = exposed[end] - exposed[start]
    comparison_change = comparison[end] - comparison[start]
    return percentage_points(exposed_change - comparison_change)


placebo = difference_in_differences(0, 1)
observed_did = difference_in_differences(1, 2)
assert placebo == 0
assert observed_did == -2
print(f'Pre-policy placebo DiD: {float(placebo):+.1f} percentage points')
print(f'Observed post-policy DiD: {float(observed_did):+.1f} percentage points in both worlds')

for label, exposed_without_policy, expected_effect in (
    ('A', 680, 4),
    ('B', 760, -4),
):
    assert 0 <= exposed_without_policy <= cohort_size
    causal_effect = percentage_points(exposed[2] - exposed_without_policy)
    untreated_trend_gap = percentage_points(
        (exposed_without_policy - exposed[1]) - (comparison[2] - comparison[1])
    )
    assert causal_effect == expected_effect
    assert observed_did == causal_effect + untreated_trend_gap
    print(f'World {label}: {exposed_without_policy}/{cohort_size} exposed workers would be employed without the policy')
    print(f'World {label}: true employment effect {float(causal_effect):+.1f} pp, untreated trend gap {float(untreated_trend_gap):+.1f} pp')

print('Identical observed data and an exact zero pre-policy placebo permit opposite causal signs.')
