from fractions import Fraction


def metrics(positive, negative, threshold=50):
    sensitivity = Fraction(sum(s >= threshold for s in positive), len(positive))
    specificity = Fraction(sum(s < threshold for s in negative), len(negative))
    pair_points = sum(2 * (p > n) + (p == n) for p in positive for n in negative)
    auc = Fraction(pair_points, 2 * len(positive) * len(negative))
    return sensitivity, specificity, auc


def report(label, values):
    sensitivity, specificity, auc = values
    print(f'{label}: sensitivity={sensitivity}, specificity={specificity}, AUROC={auc}')


# Synthetic scores, not patient data or estimates of clinical performance.
attr = tuple(range(70, 90)) * 5
nonamyloid = tuple(range(10, 30)) * 5
common_al = tuple(range(90, 100)) * 10
separated_al = nonamyloid

# The two score distributions agree on every observed record, not just on summary metrics.
observed = metrics(attr, nonamyloid)
separated = metrics(attr, nonamyloid + separated_al)
confounded = metrics(attr, nonamyloid + common_al)
assert observed == separated == (1, 1, 1)
assert confounded == (1, Fraction(1, 2), Fraction(1, 2))
report('Observed screen in both cases: 100 ATTR, 100 nonamyloid, 0 AL', observed)
report('Referral example A: 100 AL added, all below threshold', separated)
report('Referral example B: 100 AL added, all above every ATTR score', confounded)

# Hold the negative-class mix fixed and vary the unobserved AL false positives.
possible = set()
for false_positives in range(101):
    al = common_al[:false_positives] + separated_al[false_positives:]
    possible.add(Fraction(sum(s < 50 for s in nonamyloid + al), 200))
assert len(possible) == 101 and min(possible) == Fraction(1, 2) and max(possible) == 1
print(f'Same observed screen: {len(possible)} attainable referral specificities from {min(possible)} to {max(possible)} at a fixed 50% AL share among negatives.')
