from collections import Counter
from fractions import Fraction


def build_world(treatment_accuracy):
    rows = []
    for arm, high_vividness, accuracy in (
        ('control', 40, Fraction(7, 10)),
        ('treatment', 80, treatment_accuracy),
    ):
        for vivid, count in ((1, high_vividness), (0, 100 - high_vividness)):
            for report in (0, 1):
                per_report = count // 2
                matches = per_report * accuracy
                assert matches.denominator == 1
                for i in range(per_report):
                    true_detail = report if i < matches else 1 - report
                    rows.append((arm, vivid, report, true_detail))
    return rows


def contrast(rows, outcome):
    means = {}
    for arm in ('control', 'treatment'):
        group = [row for row in rows if row[0] == arm]
        means[arm] = Fraction(sum(outcome(row) for row in group), len(group))
    return means['treatment'] - means['control']


better = build_world(Fraction(9, 10))
worse = build_world(Fraction(1, 2))
observable = lambda rows: [row[:3] for row in rows]
assert observable(better) == observable(worse)
truth_marginal = lambda rows: Counter((arm, vivid, truth) for arm, vivid, report, truth in rows)
assert truth_marginal(better) == truth_marginal(worse)
vividness = contrast(better, lambda row: row[1])
accuracy_better = contrast(better, lambda row: row[2] == row[3])
accuracy_worse = contrast(worse, lambda row: row[2] == row[3])
assert (vividness, accuracy_better, accuracy_worse) == (Fraction(2, 5), Fraction(1, 5), Fraction(-1, 5))
print(f'All {len(better)} observable rows match exactly: arm, vividness, and reported answer.')
print('Even the true-answer counts within each arm and vividness stratum match.')
print(f'Observed treatment effect on high vividness in both worlds: {100 * float(vividness):+.0f} percentage points')
print(f'True treatment effect on recall accuracy in world A: {100 * float(accuracy_better):+.0f} percentage points')
print(f'True treatment effect on recall accuracy in world B: {100 * float(accuracy_worse):+.0f} percentage points')
print('The sign of the recall-accuracy effect is not identified without linking reports to independently known answers.')
