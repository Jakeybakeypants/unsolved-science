from fractions import Fraction


def confusion(rows):
    return tuple(sum(label == actual and prediction == predicted
                     for _, label, prediction in rows)
                 for actual, predicted in ((1, 1), (1, 0), (0, 1), (0, 0)))


def recall(counts):
    true_positives, false_negatives, _, _ = counts
    return Fraction(true_positives, true_positives + false_negatives)


def fixture(detections):
    rows = []
    for group in ('A', 'B'):
        rows.extend((group, 1, int(i < detections[group])) for i in range(100))
        rows.extend((group, 0, 0) for _ in range(100))
    return rows


balanced = fixture({'A': 90, 'B': 90})
blind_spot = fixture({'A': 100, 'B': 80})
# Use a smaller group B so all 20 misses can concentrate there.
# Both classifiers are evaluated on the same group and label sequence.
def restrict(rows):
    return [row for i, row in enumerate(rows) if not 220 <= i < 300]


balanced = restrict(fixture({'A': 84, 'B': 16}))
blind_spot = restrict(fixture({'A': 100, 'B': 0}))
assert [(g, y) for g, y, _ in balanced] == [(g, y) for g, y, _ in blind_spot]
assert confusion(balanced) == confusion(blind_spot) == (100, 20, 0, 200)
for name, rows in (('distributed misses', balanced), ('all misses in B', blind_spot)):
    pooled = confusion(rows)
    group_b = confusion([row for row in rows if row[0] == 'B'])
    print(f'{name}: TP/FN/FP/TN={pooled}, pooled recall={recall(pooled)}, B recall={recall(group_b)}')
assert recall(confusion([row for row in balanced if row[0] == 'B'])) == Fraction(4, 5)
assert recall(confusion([row for row in blind_spot if row[0] == 'B'])) == 0
