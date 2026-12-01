from fractions import Fraction


def mean(values):
    return Fraction(sum(values), len(values))


def brier(predictions, labels):
    return mean([(prediction - label) ** 2 for prediction, label in zip(predictions, labels, strict=True)])


def main():
    prescribed_doses = 10
    dispensing_records = [(0, prescribed_doses)] * 100
    refill_labels = [int(day == 0 and quantity >= prescribed_doses) for day, quantity in dispensing_records]
    predictions = refill_labels.copy()
    baseline = [Fraction(1, 2)] * len(predictions)

    worlds = {
        'high implementation': [(1,) * 9 + (0,)] * len(predictions),
        'low implementation': [(1,) + (0,) * 9] * len(predictions),
    }
    proxy_score = brier(predictions, refill_labels)
    proxy_baseline = brier(baseline, refill_labels)
    assert proxy_score == 0 and proxy_baseline == Fraction(1, 4)
    print(f'Identical dispensing records in both worlds. Coverage Brier score {float(proxy_score):.2f} versus baseline {float(proxy_baseline):.2f}.')

    clinical_scores = []
    adherence_rates = []
    for name, histories in worlds.items():
        assert all(len(history) == prescribed_doses and sum(history) <= quantity for history, (_, quantity) in zip(histories, dispensing_records, strict=True))
        adherence_rates.append(mean([Fraction(sum(history), prescribed_doses) for history in histories]))
        labels = [int(5 * sum(history) >= 4 * prescribed_doses) for history in histories]
        score = brier(predictions, labels)
        clinical_scores.append(score)
        print(f'{name}: mean doses taken {float(adherence_rates[-1]):.0%}, patients taking at least 80% of doses {float(mean(labels)):.0%}, adherence Brier score {float(score):.2f} versus baseline {float(brier(baseline, labels)):.2f}.')

    assert adherence_rates[0] - adherence_rates[1] == Fraction(4, 5)
    assert clinical_scores == [0, 1]
    print('The same 0.25 coverage-score improvement is compatible with an 80-percentage-point gap in mean doses taken and a reversal of the adherence-score comparison.')


if __name__ == '__main__':
    main()
