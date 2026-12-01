from fractions import Fraction
from random import Random


def make_cohort(seed, first_case_id):
    rng = Random(seed)
    rows = []
    for imaging_sign in (0, 1):
        pathology_labels = [imaging_sign] * 24 + [1 - imaging_sign] * 8
        rng.shuffle(pathology_labels)
        for pathology_label in pathology_labels:
            case_id = first_case_id + len(rows)
            rows.append((case_id, imaging_sign, pathology_label))
    rng.shuffle(rows)
    return rows


def balanced_accuracy(rows, predict):
    correct = [0, 0]
    total = [0, 0]
    for case_id, imaging_sign, pathology_label in rows:
        total[pathology_label] += 1
        correct[pathology_label] += predict(case_id, imaging_sign) == pathology_label
    return (Fraction(correct[0], total[0]) + Fraction(correct[1], total[1])) / 2


def imaging_baseline(case_id, imaging_sign):
    return imaging_sign


public = make_cohort(seed=20403, first_case_id=0)
fresh = make_cohort(seed=20404, first_case_id=64)
public_answers = {case_id: label for case_id, _, label in public}
assert public_answers.keys().isdisjoint(case_id for case_id, _, _ in fresh)


def case_lookup(case_id, imaging_sign):
    return public_answers.get(case_id, 0)


scores = []
for name, cohort in [('Public fixed-seed cohort', public), ('Fresh disjoint cohort', fresh)]:
    baseline = balanced_accuracy(cohort, imaging_baseline)
    lookup = balanced_accuracy(cohort, case_lookup)
    scores.append((baseline, lookup))
    print(f'{name} ({len(cohort)} cases): baseline={float(baseline):.1%}, lookup={float(lookup):.1%}')

assert scores == [(Fraction(3, 4), Fraction(1)), (Fraction(3, 4), Fraction(1, 2))]
assert scores[0][1] > scores[0][0] and scores[1][1] < scores[1][0]
print('The lookup wins by 25 percentage points on the public cohort and loses by 25 on fresh cases. It ignores the imaging sign.')
