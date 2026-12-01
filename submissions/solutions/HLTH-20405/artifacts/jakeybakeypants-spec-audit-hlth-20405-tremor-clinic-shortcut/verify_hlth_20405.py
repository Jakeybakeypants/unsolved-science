from collections import Counter
from fractions import Fraction


def cohort(split, plus_counts):
    rows = []
    for clinic, n_plus in enumerate(plus_counts):
        for amplitude in (1, 2, 3, 4):
            for i in range(20):
                # All synthetic patients meet the shared ET phenotype conditions.
                # The only additional clinical sign is impaired tandem gait
                # of uncertain significance, which supplies the ET-plus label.
                subject = (split, clinic, amplitude, i)
                rows.append((subject, clinic, amplitude, int(i < n_plus)))
    return rows


def fit(rows):
    counts = Counter((clinic, label) for _, clinic, _, label in rows)
    return {clinic: int(counts[clinic, 1] > counts[clinic, 0])
            for clinic in (0, 1)}


def accuracy(rows, rule):
    return Fraction(sum(rule[clinic] == label for _, clinic, _, label in rows), len(rows))


def balanced_accuracy(rows, rule):
    recalls = []
    for y in (0, 1):
        clinics = [clinic for _, clinic, _, label in rows if label == y]
        recalls.append(Fraction(sum(rule[clinic] == y for clinic in clinics), len(clinics)))
    return sum(recalls) / 2


train = cohort('train', (1, 19))
internal = cohort('internal', (1, 19))
shifted = cohort('shifted', (19, 1))
rows = train + internal + shifted
assert len({subject for subject, _, _, _ in rows}) == len(rows)
rule = fit(train)
assert rule == {0: 0, 1: 1}
print('Synthetic audit: 160 distinct patients per cohort; 50% ET-plus in each cohort')
print('Fitted classifier: clinic 0 predicts ET; clinic 1 predicts ET-plus')
for name, test in [('Internal holdout', internal), ('Referral-shift holdout', shifted)]:
    assert sum(label for _, _, _, label in test) * 2 == len(test)
    print(f'{name}: accuracy={float(accuracy(test, rule)):.1%}, pooled balanced accuracy={float(balanced_accuracy(test, rule)):.1%}')
    for clinic in (0, 1):
        stratum = [row for row in test if row[1] == clinic]
        prevalence = sum(row[3] for row in stratum) / len(stratum)
        print(f'  clinic {clinic}: ET-plus prevalence={prevalence:.1%}, balanced accuracy={float(balanced_accuracy(stratum, rule)):.1%}')
        assert balanced_accuracy(stratum, rule) == Fraction(1, 2)
assert accuracy(internal, rule) == balanced_accuracy(internal, rule) == Fraction(19, 20)
assert accuracy(shifted, rule) == balanced_accuracy(shifted, rule) == Fraction(1, 20)
print('Proof: pooled performance drops 90 percentage points without changing the reference rule or overall class balance.')
