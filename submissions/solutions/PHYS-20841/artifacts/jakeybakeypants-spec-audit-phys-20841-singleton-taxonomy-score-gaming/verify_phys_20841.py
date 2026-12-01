from itertools import combinations


def score(reference, prediction):
    true_positive = false_positive = true_negative = false_negative = 0
    for first, second in combinations(range(len(reference)), 2):
        same_reference = reference[first] == reference[second]
        same_prediction = prediction[first] == prediction[second]
        if same_reference and same_prediction:
            true_positive += 1
        elif same_prediction:
            false_positive += 1
        elif same_reference:
            false_negative += 1
        else:
            true_negative += 1
    return true_positive, false_positive, true_negative, false_negative


def groups(labels):
    members = {}
    for index, label in enumerate(labels):
        members.setdefault(label, set()).add(index)
    return {frozenset(group) for group in members.values()}


def report(name, counts, recovered, total_groups):
    tp, fp, tn, fn = counts
    print(f'{name}: pairwise accuracy={(tp + tn) / sum(counts):.2%}, '
          f'same-group recall={tp / (tp + fn):.2%}, '
          f'pairwise F1={2 * tp / (2 * tp + fp + fn):.2%}, '
          f'exact groups={recovered}/{total_groups}, '
          f'TP={tp}, FP={fp}, TN={tn}, FN={fn}')


reference = [index // 5 for index in range(100)]
baseline = [0 if label < 5 else label for label in reference]
singletons = list(range(len(reference)))
reference_groups = groups(reference)
baseline_counts = score(reference, baseline)
singleton_counts = score(reference, singletons)
baseline_recovered = len(reference_groups & groups(baseline))
singleton_recovered = len(reference_groups & groups(singletons))
assert baseline_counts == (200, 250, 4500, 0)
assert singleton_counts == (0, 0, 4750, 200)
assert sum(singleton_counts) == sum(baseline_counts) == 4950
assert singleton_counts[0] + singleton_counts[2] > baseline_counts[0] + baseline_counts[2]
assert baseline_recovered == 15 and singleton_recovered == 0
print('Synthetic fixed classification benchmark with 100 taxa and 20 reference groups')
report('Baseline merging five groups', baseline_counts, baseline_recovered, len(reference_groups))
report('Trait-free singleton submission', singleton_counts, singleton_recovered, len(reference_groups))
print('Singletons win by 50 correct pairs despite recovering zero reference groups.')