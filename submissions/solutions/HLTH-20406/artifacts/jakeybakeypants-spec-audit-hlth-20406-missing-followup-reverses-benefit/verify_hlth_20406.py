from fractions import Fraction


def mean_improvement(baseline, followup):
    assert len(baseline) == len(followup) and baseline
    return Fraction(sum(before - after for before, after in zip(baseline, followup)), 100 * len(baseline))


# Values are hundredths of logMAR. Lower scores indicate better acuity.
baseline = [70] * 100
observed = [50] * 60
missing_count = len(baseline) - len(observed)
completions = {
    'missing eyes improve': observed + [50] * missing_count,
    'missing eyes worsen': observed + [120] * missing_count,
}
observed_mean = mean_improvement(baseline[:len(observed)], observed)
print(f'Observed follow-up: {len(observed)}/{len(baseline)} eyes')
print(f'Complete-case mean improvement: {float(observed_mean):+.2f} logMAR')
cohort_means = {}
for label, followup in completions.items():
    assert followup[:len(observed)] == observed
    cohort_means[label] = mean_improvement(baseline, followup)
    print(f'{label}: full-cohort mean improvement {float(cohort_means[label]):+.2f} logMAR')
assert observed_mean == Fraction(1, 5)
assert cohort_means['missing eyes improve'] == Fraction(1, 5)
assert cohort_means['missing eyes worsen'] == Fraction(-2, 25)
print('Identical observed records permit opposite signs of full-cohort change.')
