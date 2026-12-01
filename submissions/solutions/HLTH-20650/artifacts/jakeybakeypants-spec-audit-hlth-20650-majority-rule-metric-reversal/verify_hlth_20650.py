from fractions import Fraction


def scores(labels, predictions):
    pairs = tuple(zip(labels, predictions, strict=True))
    positives = sum(actual == 1 for actual, _ in pairs)
    negatives = len(pairs) - positives
    true_positives = sum(actual == predicted == 1 for actual, predicted in pairs)
    true_negatives = sum(actual == predicted == 0 for actual, predicted in pairs)
    accuracy = Fraction(true_positives + true_negatives, len(pairs))
    sensitivity = Fraction(true_positives, positives)
    specificity = Fraction(true_negatives, negatives)
    return accuracy, sensitivity, (sensitivity + specificity) / 2


def main():
    # Synthetic case flags for a fictional research-ethics triage task.
    labels = [1] * 20 + [0] * 80
    baseline = [1] * 15 + [0] * 5 + [0] * 60 + [1] * 20
    always_clear = [0] * len(labels)
    baseline_scores = scores(labels, baseline)
    candidate_scores = scores(labels, always_clear)
    assert candidate_scores[0] > baseline_scores[0]
    assert candidate_scores[1] == 0 < baseline_scores[1]
    assert candidate_scores[2] < baseline_scores[2]
    for name, (accuracy, sensitivity, balanced_accuracy) in (
        ('Baseline', baseline_scores), ('Always clear', candidate_scores)
    ):
        print(f'{name}: accuracy={accuracy:.0%}, flag recall={sensitivity:.0%}, '
              f'balanced accuracy={balanced_accuracy:.0%}')
    print(f'Accuracy gain: {100 * (candidate_scores[0] - baseline_scores[0])} percentage points')
    print(f'Flag recall loss: {100 * (baseline_scores[1] - candidate_scores[1])} percentage points')
    print('The selected metric reverses which system beats the baseline.')


if __name__ == '__main__':
    main()
