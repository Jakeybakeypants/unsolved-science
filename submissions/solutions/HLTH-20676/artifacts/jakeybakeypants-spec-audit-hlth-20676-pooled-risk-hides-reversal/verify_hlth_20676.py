from fractions import Fraction


def pooled_risk(rows):
    return Fraction(sum(events for events, _ in rows), sum(total for _, total in rows))


def standardized_risk(rows):
    return sum(Fraction(events, total) for events, total in rows) / len(rows)


# Synthetic clinical cohorts. Each row gives endpoint events and cohort size
# in one of two baseline risk strata, ordered from lower to higher risk.
cohort_a = ((4, 20), (36, 80))
cohort_b = ((28, 80), (12, 20))

for label, (group_a, group_b), expected in (
    ('Dataset 1', (cohort_a, cohort_b), Fraction(-3, 20)),
    ('Dataset 2', (cohort_b, cohort_a), Fraction(3, 20)),
):
    pooled_a = pooled_risk(group_a)
    pooled_b = pooled_risk(group_b)
    stratum_differences = tuple(
        Fraction(a_events, a_total) - Fraction(b_events, b_total)
        for (a_events, a_total), (b_events, b_total) in zip(group_a, group_b, strict=True)
    )
    standardized_difference = standardized_risk(group_a) - standardized_risk(group_b)
    assert pooled_a == pooled_b == Fraction(2, 5)
    assert stratum_differences == (expected, expected)
    assert standardized_difference == expected
    print(f'{label}: pooled risks A={pooled_a}, B={pooled_b}')
    print(f'  Within-stratum A-B differences: {stratum_differences[0]}, {stratum_differences[1]}')
    print(f'  Standardized A-B difference: {100 * float(standardized_difference):+.1f} percentage points')

print('Identical pooled summaries conceal opposite standardized differences separated by 30 percentage points.')
