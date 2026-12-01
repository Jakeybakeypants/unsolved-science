from fractions import Fraction


def score(predictions, labels):
    positives = sum(labels)
    negatives = len(labels) - positives
    sensitivity = Fraction(sum(p == y == 1 for p, y in zip(predictions, labels)), positives)
    specificity = Fraction(sum(p == y == 0 for p, y in zip(predictions, labels)), negatives)
    return sensitivity, specificity, (sensitivity + specificity) / 2


# Synthetic held-out cases with a binary proxy available to the predictor.
proxy = [0] * 100 + [1] * 100
predictions = proxy.copy()
recorded_labels = proxy.copy()

# Both worlds have 50 percent target prevalence and identical submitted records.
# In one world the proxy equals the independent target. In the other it is unrelated.
target_agrees = proxy.copy()
target_unrelated = [0] * 50 + [1] * 50 + [0] * 50 + [1] * 50
assert sum(recorded_labels) == sum(target_agrees) == sum(target_unrelated) == 100

reported = score(predictions, recorded_labels)
agrees = score(predictions, target_agrees)
unrelated = score(predictions, target_unrelated)
assert reported == agrees == (1, 1, 1)
assert unrelated == (Fraction(1, 2),) * 3

print('Synthetic held-out cohort: 200 cases, 50 percent target prevalence in both worlds')
for label, result in [('Recorded proxy labels in either world', reported), ('Independent target in world A', agrees), ('Independent target in world B', unrelated)]:
    sensitivity, specificity, balanced_accuracy = result
    print(f'{label}: sensitivity={float(sensitivity):.2f}, specificity={float(specificity):.2f}, balanced accuracy={float(balanced_accuracy):.2f}')
print(f'Inflation in world B: {float(reported[2] - unrelated[2]) * 100:.0f} percentage points in balanced accuracy')
