from fractions import Fraction


def confusion(labels, predictions):
    counts = dict.fromkeys(('TP', 'FP', 'TN', 'FN'), 0)
    outcomes = {(1, 1): 'TP', (0, 1): 'FP', (0, 0): 'TN', (1, 0): 'FN'}
    for label, prediction in zip(labels, predictions, strict=True):
        counts[outcomes[label, prediction]] += 1
    return counts


def binary_metrics(counts):
    tp, fp, tn, fn = (counts[key] for key in ('TP', 'FP', 'TN', 'FN'))
    return {
        'accuracy': Fraction(tp + tn, tp + fp + tn + fn),
        'precision': Fraction(tp, tp + fp),
        'recall': Fraction(tp, tp + fn),
        'false_positive_rate': Fraction(fp, fp + tn),
    }


def main():
    rare_size = 100
    common_size = 9900
    negative_size = 10000
    labels = [1] * (rare_size + common_size) + [0] * negative_size
    negative_predictions = [1] * 100 + [0] * 9900
    broad = [1] * 99 + [0] + [1] * 9801 + [0] * 99 + negative_predictions
    blind = [0] * rare_size + [1] * common_size + negative_predictions

    broad_counts = confusion(labels, broad)
    blind_counts = confusion(labels, blind)
    assert broad_counts == blind_counts == {'TP': 9900, 'FP': 100, 'TN': 9900, 'FN': 100}
    broad_metrics = binary_metrics(broad_counts)
    blind_metrics = binary_metrics(blind_counts)
    assert broad_metrics == blind_metrics
    broad_rare_recall = Fraction(sum(broad[:rare_size]), rare_size)
    blind_rare_recall = Fraction(sum(blind[:rare_size]), rare_size)
    assert broad_rare_recall == Fraction(99, 100)
    assert blind_rare_recall == 0
    example_floor = Fraction(9, 10)
    assert broad_rare_recall >= example_floor > blind_rare_recall

    print('Identical exact aggregate confusion counts:', broad_counts)
    print('Identical exact aggregate metrics:', {key: str(value) for key, value in broad_metrics.items()})
    print(f'Rare subtype recall: {broad_rare_recall} versus {blind_rare_recall}')
    print(f'Rare subtype recall gap in percentage points: {100 * (broad_rare_recall - blind_rare_recall)}')
    print(f'Illustrative subtype recall floor {example_floor}: broad passes, blind fails')


if __name__ == '__main__':
    main()
