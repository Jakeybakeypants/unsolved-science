from math import sqrt
from statistics import mean


def rmse(predictions, targets):
    return sqrt(mean((prediction - target) ** 2 for prediction, target in zip(predictions, targets, strict=True)))


def main():
    # Synthetic activity units and an illustrative purity cutoff.
    totals = list(range(100, 6500, 100))
    observations = totals + totals
    baseline = [mean(totals)] * len(observations)
    activity_predictions = observations.copy()

    # Every observed total occurs once on each side of the purity cutoff.
    product_activity = [total * 98 // 100 for total in totals]
    product_activity += [total * 60 // 100 for total in totals]
    purity_labels = [100 * product >= 95 * total for product, total in zip(product_activity, observations, strict=True)]
    pair_count = len(totals)
    opposing_pairs = sum(
        observations[i] == observations[i + pair_count]
        and purity_labels[i] != purity_labels[i + pair_count]
        for i in range(pair_count)
    )

    baseline_error = rmse(baseline, observations)
    candidate_error = rmse(activity_predictions, observations)
    max_correct = len(observations) - opposing_pairs
    assert candidate_error == 0 < baseline_error
    assert opposing_pairs == pair_count
    assert max_correct * 2 == len(observations)
    print(f'Total-activity RMSE in synthetic units: baseline {baseline_error:.2f}, candidate {candidate_error:.2f}')
    print(f'Identical observations with opposite purity labels: {opposing_pairs}/{pair_count} pairs')
    print(f'Maximum accuracy from total activity alone: {max_correct}/{len(observations)} = {max_correct / len(observations):.1%}')


if __name__ == '__main__':
    main()
