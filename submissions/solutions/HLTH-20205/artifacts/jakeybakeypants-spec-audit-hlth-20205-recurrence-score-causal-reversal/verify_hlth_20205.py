from collections import Counter
from fractions import Fraction

# Each row gives observed treatment, recurrence under control,
# recurrence under treatment, and the number of synthetic children.
WORLDS = {
    'benefit': [(0, 1, 1, 10), (0, 1, 0, 10), (0, 0, 0, 30),
                (1, 1, 1, 10), (1, 1, 0, 10), (1, 0, 0, 30)],
    'harm': [(0, 1, 1, 20), (0, 0, 1, 20), (0, 0, 0, 10),
             (1, 0, 1, 10), (1, 0, 0, 40)],
}


def observed_counts(rows):
    counts = Counter()
    for treatment, recurrence_control, recurrence_treated, count in rows:
        recurrence = (recurrence_control, recurrence_treated)[treatment]
        counts[treatment, recurrence] += count
    return counts


def brier_score(counts, predictions):
    total = sum(counts.values())
    return sum(count * (predictions[treatment] - recurrence) ** 2
               for (treatment, recurrence), count in counts.items()) / total


def causal_risk_difference(rows):
    total = sum(row[3] for row in rows)
    return Fraction(sum((treated - control) * count
                        for _, control, treated, count in rows), total)


def main():
    observed = observed_counts(WORLDS['benefit'])
    assert observed == observed_counts(WORLDS['harm'])
    observed_rates = {arm: Fraction(observed[arm, 1], observed[arm, 0] + observed[arm, 1])
                      for arm in (0, 1)}
    pooled_rate = Fraction(sum(observed[arm, 1] for arm in (0, 1)), sum(observed.values()))
    baseline = brier_score(observed, {0: pooled_rate, 1: pooled_rate})
    candidate = brier_score(observed, observed_rates)
    effects = {name: causal_risk_difference(rows) for name, rows in WORLDS.items()}
    assert baseline == Fraction(21, 100)
    assert candidate == Fraction(1, 5) < baseline
    assert observed_rates[1] - observed_rates[0] == Fraction(-1, 5)
    assert effects == {'benefit': Fraction(-1, 5), 'harm': Fraction(3, 10)}
    print(f'Identical observed counts (treatment, recurrence): {sorted(observed.items())}')
    print(f'Brier score in both worlds: baseline {float(baseline):.2f}, candidate {float(candidate):.2f}')
    print(f'Observed recurrence difference: {float(observed_rates[1] - observed_rates[0]):+.0%}')
    for name, effect in effects.items():
        print(f'{name} world, true treatment-minus-control recurrence risk: {float(effect):+.0%}')


if __name__ == '__main__':
    main()
