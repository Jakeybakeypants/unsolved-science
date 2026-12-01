from fractions import Fraction


def main():
    times = range(11)
    submitted_catch = [200 - 10 * t for t in times]
    falling_stock = [2000 - 100 * t for t in times]
    rising_stock = [1000 + 100 * t for t in times]
    observation_means = []
    for label, stock in [('falling', falling_stock), ('rising', rising_stock)]:
        catchability = [Fraction(c, n) for c, n in zip(submitted_catch, stock)]
        assert all(0 < q < 1 for q in catchability)
        means = [q * n for q, n in zip(catchability, stock)]
        observation_means.append(means)
        print(f'{label}: abundance {stock[0]} to {stock[-1]}, catchability {catchability[0]} to {catchability[-1]}, expected catch {means[0]} to {means[-1]}')

    falling_means, rising_means = observation_means
    assert falling_means == rising_means == submitted_catch
    print('Independent Poisson catch counts have identical joint laws in both worlds.')

    # Score one-step predictions on the deterministic expected-catch sequence.
    targets = rising_means[1:]
    predictions = submitted_catch[1:]
    persistence = rising_means[:-1]
    n = len(targets)
    candidate_mse = sum((p - y) ** 2 for p, y in zip(predictions, targets)) / n
    baseline_mse = sum((p - y) ** 2 for p, y in zip(persistence, targets)) / n
    assert candidate_mse == 0 and baseline_mse == 100
    print(f'Deterministic catch MSE: submission {candidate_mse}, persistence {baseline_mse}')

    # For independent Poisson counts, variance equals the mean. The submitted
    # prediction is deterministic; persistence uses the previous observed count.
    noisy_candidate_mse = candidate_mse + sum(targets) / n
    noisy_baseline_mse = baseline_mse + sum(targets) / n + sum(persistence) / n
    assert noisy_candidate_mse == 145 and noisy_baseline_mse == 400
    print(f'Expected Poisson catch MSE: submission {noisy_candidate_mse}, persistence {noisy_baseline_mse}')

    submitted_change = falling_stock[-1] - falling_stock[0]
    true_change = rising_stock[-1] - rising_stock[0]
    assert submitted_change == -1000 and true_change == 1000
    print(f'In the rising-stock world: submitted change {submitted_change:+d}, true change {true_change:+d}, absolute error {abs(submitted_change - true_change)} fish')


if __name__ == '__main__':
    main()
