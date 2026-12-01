from collections import Counter

NONE, ANXIETY, DEPRESSION, BOTH = range(4)
SWAP = {NONE: NONE, ANXIETY: DEPRESSION, DEPRESSION: ANXIETY, BOTH: BOTH}
truth = []
reference = []
for label, count in ((NONE, 1600), (ANXIETY, 160), (DEPRESSION, 160), (BOTH, 80)):
    errors = count // 20
    truth.extend([label] * count)
    reference.extend([label] * (count - errors))
    reference.extend([BOTH if label == NONE else NONE] * errors)
swapped = [SWAP[label] for label in reference]

pooled_truth = [label != NONE for label in truth]
pooled_reference = [label != NONE for label in reference]
pooled_swapped = [label != NONE for label in swapped]
assert pooled_reference == pooled_swapped
assert Counter(reference) == Counter(swapped)

confusion = Counter(zip(pooled_truth, pooled_reference))
tn, fp, fn, tp = [confusion[key] for key in ((False, False), (False, True), (True, False), (True, True))]
print(f'Paired synthetic primary-care cases: {len(truth)}')
print(f'Both submissions: TN={tn}, FP={fp}, FN={fn}, TP={tp}')
print(f'Both submissions: pooled sensitivity={tp / (tp + fn):.1%}, specificity={tn / (tn + fp):.1%}')
print('Pooled predictions match on every case; predicted label totals also match.')


def recall(predictions, label):
    return sum(actual == label and predicted == label for actual, predicted in zip(truth, predictions)) / truth.count(label)


for label, name in ((ANXIETY, 'Anxiety only'), (DEPRESSION, 'Depression only')):
    first, second = recall(reference, label), recall(swapped, label)
    assert (first, second) == (0.95, 0.0)
    print(f'{name} exact-label recall: reference={first:.1%}, swapped={second:.1%}')

exclusive_detected = [(actual, predicted) for actual, predicted in zip(truth, swapped) if actual in (ANXIETY, DEPRESSION) and predicted != NONE]
assert len(exclusive_detected) == 304
assert all(predicted == SWAP[actual] for actual, predicted in exclusive_detected)
print(f'Swapped submission assigns the opposite diagnosis to all {len(exclusive_detected)} detected single-disorder cases.')
