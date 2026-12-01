from fractions import Fraction


def metrics(outcomes, predictions):
    pairs = list(zip(outcomes, predictions, strict=True))
    true_positives = sum(y == 1 and p == 1 for y, p in pairs)
    true_negatives = sum(y == 0 and p == 0 for y, p in pairs)
    positives = sum(outcomes)
    negatives = len(outcomes) - positives
    accuracy = Fraction(true_positives + true_negatives, len(outcomes))
    sensitivity = Fraction(true_positives, positives)
    specificity = Fraction(true_negatives, negatives)
    return accuracy, sensitivity, (sensitivity + specificity) / 2


def main():
    # Synthetic cohort with a binary reference outcome and two score cutoffs.
    # Each row gives the score, number of positives, and number of negatives.
    strata = [(60, 80, 180), (40, 20, 720)]
    outcomes, baseline, candidate = [], [], []
    for score, positives, negatives in strata:
        count = positives + negatives
        outcomes.extend([1] * positives + [0] * negatives)
        baseline.extend([int(score >= 50)] * count)
        candidate.extend([int(score >= 70)] * count)

    baseline_metrics = metrics(outcomes, baseline)
    candidate_metrics = metrics(outcomes, candidate)
    assert baseline_metrics == (Fraction(4, 5), Fraction(4, 5), Fraction(4, 5))
    assert candidate_metrics == (Fraction(9, 10), Fraction(0), Fraction(1, 2))
    assert candidate_metrics[0] > baseline_metrics[0]
    assert candidate_metrics[2] < baseline_metrics[2]
    for label, result in [('Baseline', baseline_metrics), ('Candidate', candidate_metrics)]:
        accuracy, sensitivity, balanced_accuracy = result
        print(f'{label}: accuracy {accuracy:.0%}, sensitivity {sensitivity:.0%}, balanced accuracy {balanced_accuracy:.0%}')
    print(f'Missed positives: baseline {sum(outcomes) - sum(y * p for y, p in zip(outcomes, baseline, strict=True))}, candidate {sum(outcomes) - sum(y * p for y, p in zip(outcomes, candidate, strict=True))}, out of {sum(outcomes)}')
    print('Strict baseline comparison: candidate wins on accuracy and loses on balanced accuracy.')


if __name__ == '__main__':
    main()
