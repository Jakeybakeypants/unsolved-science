from fractions import Fraction


def confusion_counts(observed, predicted):
    tp = sum(y == 1 and p == 1 for y, p in zip(observed, predicted, strict=True))
    fp = sum(y == 0 and p == 1 for y, p in zip(observed, predicted, strict=True))
    fn = sum(y == 1 and p == 0 for y, p in zip(observed, predicted, strict=True))
    tn = sum(y == 0 and p == 0 for y, p in zip(observed, predicted, strict=True))
    return tp, fp, fn, tn


def scores(counts):
    tp, fp, fn, tn = counts
    accuracy = Fraction(tp + tn, sum(counts))
    detection = Fraction(tp, tp + fn)
    false_positive_rate = Fraction(fp, fp + tn)
    critical_success = Fraction(tp, tp + fp + fn)
    return accuracy, detection, false_positive_rate, critical_success


def main():
    observed = [1] * 100 + [0] * 9900
    forecasts = {
        'Always quiet': [0] * 10000,
        'Event-sensitive forecast': [1] * 200 + [0] * 9800,
        'Event-sensitive with one additional false alarm': [1] * 201 + [0] * 9799,
    }
    results = {}
    print('Synthetic illustration of the prediction specification ambiguity')
    for name, predicted in forecasts.items():
        counts = confusion_counts(observed, predicted)
        result = scores(counts)
        results[name] = result
        accuracy, detection, false_positive_rate, critical_success = result
        print(f'{name}: TP, FP, FN, TN = {counts}')
        print(f'  Accuracy={accuracy}, detection={detection}, false-positive rate={false_positive_rate}, critical success index={critical_success}')
    quiet, sensitive, extra_alarm = results.values()
    assert quiet[0] == sensitive[0] == Fraction(99, 100)
    assert quiet[1] == quiet[3] == 0
    assert sensitive[1] == 1 and sensitive[3] == Fraction(1, 2)
    assert quiet[0] > extra_alarm[0] and quiet[3] < extra_alarm[3]
    print('Exact accuracy ties zero and complete event detection. One additional false alarm makes accuracy prefer zero detection while critical success still prefers complete detection.')


if __name__ == '__main__':
    main()
