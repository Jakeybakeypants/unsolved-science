from fractions import Fraction


def scores(labels, predictions):
    recall = {}
    hits = 0
    for label in (0, 1):
        group = [prediction for truth, prediction in zip(labels, predictions) if truth == label]
        correct = group.count(label)
        hits += correct
        recall[label] = Fraction(correct, len(group))
    return Fraction(hits, len(labels)), sum(recall.values()) / 2, recall


def main():
    # Synthetic visual anomaly triage: 0 is routine, 1 is anomalous.
    labels = [0] * 900 + [1] * 100
    constant = [0] * 1000
    detector = [0] * 630 + [1] * 270 + [1] * 90 + [0] * 10
    pooled_a, balanced_a, recall_a = scores(labels, constant)
    pooled_b, balanced_b, recall_b = scores(labels, detector)
    assert (pooled_a, balanced_a, recall_a[1]) == (Fraction(9, 10), Fraction(1, 2), 0)
    assert (pooled_b, balanced_b, recall_b[1]) == (Fraction(18, 25), Fraction(4, 5), Fraction(9, 10))
    assert pooled_a > pooled_b and balanced_a < balanced_b
    threshold = Fraction(3, 4)
    assert pooled_a >= threshold > pooled_b
    assert balanced_b >= threshold > balanced_a
    routine_advantage = recall_a[0] - recall_b[0]
    anomaly_disadvantage = recall_b[1] - recall_a[1]
    crossover = routine_advantage / (routine_advantage + anomaly_disadvantage)
    assert crossover == Fraction(1, 4)
    for name, pooled, balanced, recall in [('Always routine', pooled_a, balanced_a, recall_a), ('Detector', pooled_b, balanced_b, recall_b)]:
        print(f'{name}: pooled accuracy={pooled}, balanced accuracy={balanced}, anomaly recall={recall[1]}')
    print(f'At illustrative threshold {threshold}, pooled accuracy passes only the always-routine rule; balanced accuracy passes only the detector.')
    print(f'With class recalls fixed, the pooled ranking reverses as anomaly prevalence crosses {crossover}.')


if __name__ == '__main__':
    main()
