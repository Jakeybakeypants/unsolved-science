from collections import Counter

N = 10000
POS = 2000
TP = 1800
NEG = N - POS


def cohort(false_negatives):
    return ([(1, 1)] * TP + [(1, 0)] * (POS - TP)
            + [(0, 1)] * false_negatives
            + [(0, 0)] * (NEG - false_negatives))


def review_record(rows):
    # Run the independent reference test only on index-positive patients.
    return [(index, truth if index else None) for index, truth in rows]


def metrics(rows):
    tp = sum(index == 1 and truth == 1 for index, truth in rows)
    fn = sum(index == 0 and truth == 1 for index, truth in rows)
    tn = sum(index == 0 and truth == 0 for index, truth in rows)
    return tp / (tp + fn), tn / (tn + fn), 1000 * fn / len(rows)


world_a = cohort(200)
world_b = cohort(1800)
record_a = review_record(world_a)
record_b = review_record(world_b)
assert record_a == record_b
counts = Counter(record_a)
assert counts == {(1, 1): 1800, (1, 0): 200, (0, None): 8000}
assert counts[(1, 1)] / sum(ref == 1 for _, ref in record_a) == 1
print(f'All {N} visible patient records are identical across worlds: {dict(counts)}')
print(f'Reference-confirmed fraction among index positives: {TP / POS:.1%}')
print('Sensitivity computed only on reference-tested rows: 100.0% in both worlds')
for name, rows in [('A', world_a), ('B', world_b)]:
    sensitivity, npv, missed = metrics(rows)
    print(f'World {name}: true sensitivity {sensitivity:.1%}; negative predictive value {npv:.1%}; {missed:.0f} missed infections per 1,000 tested')
assert metrics(world_a)[0] == 0.90
assert metrics(world_b)[0] == 0.50
cutoff = 0.80
assert metrics(world_a)[0] >= cutoff > metrics(world_b)[0]
print(f'The identical evidence supports opposite verdicts at an illustrative {cutoff:.0%} sensitivity cutoff.')
print(f'Sharp sensitivity bounds from the visible record alone: {TP / (TP + NEG):.2%} to 100.00%. Either endpoint is attainable by assigning all unverified cases the same reference status.')
