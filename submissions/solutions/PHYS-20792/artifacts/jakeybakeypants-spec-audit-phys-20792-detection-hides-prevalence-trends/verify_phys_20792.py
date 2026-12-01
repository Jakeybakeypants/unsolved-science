from fractions import Fraction
from math import comb


def count_distribution(sample_size, report_probability):
    return tuple(
        comb(sample_size, count)
        * report_probability ** count
        * (1 - report_probability) ** (sample_size - count)
        for count in range(sample_size + 1)
    )


def expected_brier(report_probabilities, forecasts):
    return sum(
        probability * (1 - forecast) ** 2
        + (1 - probability) * forecast ** 2
        for probability, forecast in zip(report_probabilities, forecasts)
    ) / len(report_probabilities)


def main():
    # Two independent surveys with perfect specificity and 100 hosts each.
    scenarios = (
        ('rising', (Fraction(1, 10), Fraction(1, 5)), (Fraction(1, 5), Fraction(1, 5))),
        ('falling', (Fraction(2, 5), Fraction(1, 10)), (Fraction(1, 20), Fraction(2, 5))),
    )
    observables = []
    for label, prevalence, sensitivity in scenarios:
        report_probabilities = tuple(p * s for p, s in zip(prevalence, sensitivity))
        distributions = tuple(count_distribution(100, q) for q in report_probabilities)
        observables.append((report_probabilities, distributions))
        change = 100 * (prevalence[1] - prevalence[0])
        counts = tuple(float(100 * q) for q in report_probabilities)
        print(f'{label}: prevalence change {float(change):+.1f} percentage points, expected positives {counts}')

    (probabilities, first_laws), (_, second_laws) = observables
    marginal_tv = tuple(
        sum(abs(a - b) for a, b in zip(first, second)) / 2
        for first, second in zip(first_laws, second_laws)
    )
    assert marginal_tv == (0, 0)
    # Independence gives equal joint laws. With equal prior weights, any
    # decision rule based only on the counts has direction accuracy 1/2.
    print('Exact joint total variation: 0; best direction accuracy under equal priors: 50%')

    # Illustrative benchmark on reported positives with equal survey weights.
    pooled = sum(probabilities) / len(probabilities)
    baseline = expected_brier(probabilities, (pooled,) * len(probabilities))
    candidate = expected_brier(probabilities, probabilities)
    assert baseline - candidate == Fraction(1, 10000)
    print(f'Expected report Brier score in either scenario: {float(candidate):.4f} vs pooled baseline {float(baseline):.4f}')


if __name__ == '__main__':
    main()
