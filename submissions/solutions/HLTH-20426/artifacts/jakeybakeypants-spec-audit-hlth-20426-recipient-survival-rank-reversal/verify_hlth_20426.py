from fractions import Fraction

# Synthetic one-year potential outcomes from a common listing date.
# The first 100 and last 100 members of each stratum have identical outcome counts.
cohort = []
for stratum, untreated_count, treated_count in [('lower-risk', 18, 19), ('higher-risk', 4, 14)]:
    for i in range(200):
        rank = i % 20
        cohort.append((stratum, i, int(rank < untreated_count), int(rank < treated_count)))


def score(policy):
    recipients = 0
    recipient_survivors = 0
    cohort_survivors = 0
    for stratum, i, untreated, treated in cohort:
        if policy(stratum, i):
            recipients += 1
            recipient_survivors += treated
            cohort_survivors += treated
        else:
            cohort_survivors += untreated
    assert recipients == 200
    return Fraction(recipient_survivors, recipients), Fraction(cohort_survivors, len(cohort))


baseline = score(lambda stratum, i: i < 100)
lower_risk_first = score(lambda stratum, i: stratum == 'lower-risk')
higher_risk_first = score(lambda stratum, i: stratum == 'higher-risk')
assert lower_risk_first[0] > baseline[0] > higher_risk_first[0]
assert lower_risk_first[1] < baseline[1] < higher_risk_first[1]
assert (baseline[1] - lower_risk_first[1]) * len(cohort) == 45

print('Synthetic cohort: 400 listed candidates, 200 grafts per policy')
for name, result in [('Balanced baseline', baseline), ('Lower-risk first', lower_risk_first), ('Higher-risk first', higher_risk_first)]:
    print(f'{name}: recipient survival={float(result[0]):.2%}; all-listed survival={float(result[1]):.2%}')
print('Recipient-only scoring rewards a 12.50 percentage-point gain while all-listed survival falls by 11.25 points: 45 fewer one-year survivors.')