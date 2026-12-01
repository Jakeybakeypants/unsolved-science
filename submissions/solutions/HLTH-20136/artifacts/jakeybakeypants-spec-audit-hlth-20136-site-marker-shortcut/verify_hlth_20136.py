from random import Random
from statistics import mean


def mae(predictions, targets):
    return mean(abs(prediction - target) for prediction, target in zip(predictions, targets, strict=True))


def main():
    # Two synthetic radiographic severity levels with a balanced case mix.
    # The morphology feature identifies severity in 80 of 100 cases per level.
    cases = [
        (severity, severity if index < 80 else 1 - severity)
        for severity in (0, 1)
        for index in range(100)
    ]
    Random(20136).shuffle(cases)
    targets = [2 + 8 * severity for severity, _ in cases]
    baseline = [2 + 8 * morphology for _, morphology in cases]

    # Two synthetic acquisition regimes with the same labels and morphology.
    aligned_markers = [severity for severity, _ in cases]
    reversed_markers = [1 - marker for marker in aligned_markers]
    assert sum(aligned_markers) == sum(reversed_markers) == 100
    aligned_predictions = [2 + 8 * marker for marker in aligned_markers]
    reversed_predictions = [2 + 8 * marker for marker in reversed_markers]

    baseline_mae = mae(baseline, targets)
    aligned_mae = mae(aligned_predictions, targets)
    reversed_mae = mae(reversed_predictions, targets)
    assert (baseline_mae, aligned_mae, reversed_mae) == (1.6, 0.0, 8.0)
    print(f'Synthetic fixed-seed benchmark, n={len(targets)}, lower MAE is better')
    print(f'Aligned site marker: candidate MAE={aligned_mae:.2f}, baseline MAE={baseline_mae:.2f}, improvement={baseline_mae - aligned_mae:.2f}')
    print(f'Reversed site marker: candidate MAE={reversed_mae:.2f}, baseline MAE={baseline_mae:.2f}, candidate error is {reversed_mae / baseline_mae:.1f}x baseline')
    print('The paired regimes preserve the targets, morphology feature, and marginal site counts.')


if __name__ == '__main__':
    main()
