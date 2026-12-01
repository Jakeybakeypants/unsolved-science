from fractions import Fraction


def cohort(unverified_events):
    # Each row is (index test positive, endpoint verified, endpoint present).
    return ([(1, 1, 1)] * 120 + [(1, 1, 0)] * 80
            + [(0, 1, 1)] * 5 + [(0, 1, 0)] * 95
            + [(0, 0, 1)] * unverified_events
            + [(0, 0, 0)] * (700 - unverified_events))


def visible(rows):
    return [(test, event if verified else None) for test, verified, event in rows]


def negative_risk(rows):
    negatives = [event for test, _, event in rows if test == 0]
    return Fraction(sum(negatives), len(negatives))


low = cohort(7)
high = cohort(140)
observed = visible(low)
assert observed == visible(high)
tp = observed.count((1, 1))
fp = observed.count((1, 0))
fn = observed.count((0, 1))
tn = observed.count((0, 0))
missing = observed.count((0, None))
assert tp + fp + fn + tn + missing == len(observed) == 1000

risk_low = negative_risk(low)
risk_high = negative_risk(high)
cutoff = Fraction(1, 20)
assert risk_low < cutoff < risk_high
lower_bound = negative_risk(cohort(0))
upper_bound = negative_risk(cohort(missing))
assert lower_bound == Fraction(fn, fn + tn + missing)
assert upper_bound == Fraction(fn + missing, fn + tn + missing)

print('The two worlds have identical reviewer-visible records for all 1000 patients.')
print(f'Verified only: TP={tp}, FP={fp}, FN={fn}, TN={tn}; unverified negatives={missing}')
print(f'Verified-only sensitivity: {Fraction(tp, tp + fn):.2%}')
print(f'Verified-only event risk after a negative test: {Fraction(fn, fn + tn):.2%}')
print(f'Full-cohort event risk after a negative test: {risk_low:.3%} versus {risk_high:.3%}')
print(f'Illustrative cutoff of {cutoff:.0%}: low world passes, high world fails.')
print(f'Sharp finite-cohort bounds from the visible data alone: {lower_bound:.3%} to {upper_bound:.3%}')
