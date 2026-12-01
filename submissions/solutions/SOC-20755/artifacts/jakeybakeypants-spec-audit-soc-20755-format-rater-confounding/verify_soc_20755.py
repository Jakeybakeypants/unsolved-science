from statistics import mean

N = 24


def score(learner, is_open, rater, format_effect, rater_offset):
    baseline = 40 + learner
    variation = learner % 3 - 1
    return baseline + is_open * (format_effect + variation) + rater * rater_offset


def observed_panel(format_effect, rater_offset):
    return [
        (learner, is_open, is_open, score(learner, is_open, is_open, format_effect, rater_offset))
        for learner in range(N)
        for is_open in (0, 1)
    ]


def crossed_gap(format_effect, rater_offset):
    return mean(
        score(learner, 1, rater, format_effect, rater_offset)
        - score(learner, 0, rater, format_effect, rater_offset)
        for learner in range(N)
        for rater in (0, 1)
    )


positive = (8, 0)
negative = (-8, 16)
a = observed_panel(*positive)
b = observed_panel(*negative)
assert a == b
assert all(0 <= row[3] <= 100 for row in a)
gaps = [a[i + 1][3] - a[i][3] for i in range(0, len(a), 2)]
assert mean(gaps) == 8 and min(gaps) == 7 and max(gaps) == 9
assert crossed_gap(*positive) == 8 and crossed_gap(*negative) == -8
print(f'Identical observed records in both worlds: {len(a)} (learner, format, rater, score) rows')
print(f'Observed open-minus-reference gap: {mean(gaps):+g}; range {min(gaps):+d} to {max(gaps):+d}')
print(f'Nominal one-sided paired sign-test p-value: {2 ** (-N):.9g}')
print(f'Same-rater format gap in world A: {crossed_gap(*positive):+g}')
print(f'Same-rater format gap in world B: {crossed_gap(*negative):+g}')
print('The format and rater indicators are identical in the observed panel, so only the sum of their effects is identified.')
