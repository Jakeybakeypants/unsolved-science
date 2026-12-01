from math import isclose, sqrt


def response(dilution, loads):
    occupancy_ratio = dilution * sum(loads)
    return occupancy_ratio / (1.0 + occupancy_ratio)


def rmse(predicted, observed):
    return sqrt(sum((p - y) ** 2 for p, y in zip(predicted, observed)) / len(observed))


def main():
    # Dimensionless concentration-to-affinity ratios for two full agonists.
    # Component order: reference steroid, environmental contaminant.
    truth = (9.0, 1.0)
    swapped = (1.0, 9.0)
    baseline = (7.0, 1.0)
    contrasts = []
    for label, indices in [('public grid', range(1, 100, 2)), ('held-out grid', range(2, 101, 2))]:
        grid = [i / 100 for i in indices]
        observed = [response(d, truth) for d in grid]
        correct = [response(d, truth) for d in grid]
        alternative = [response(d, swapped) for d in grid]
        reference = [response(d, baseline) for d in grid]
        scores = [rmse(p, observed) for p in (reference, correct, alternative)]
        print(f'{label}: RMSE baseline={scores[0]:.8f}, correct={scores[1]:.8f}, swapped={scores[2]:.8f}')
        assert scores[0] > 0.01 and scores[1] == scores[2] == 0.0
        for d in grid:
            derivative = d / (1.0 + d * sum(truth)) ** 2
            contrasts.append((derivative, derivative))
    null_residual = max(abs(a - b) for a, b in contrasts)
    assert null_residual == 0.0 and any(a > 0.0 for a, b in contrasts)
    print(f'Response Jacobian rank: 1 of 2; maximum residual along (1, -1): {null_residual:.8f}')
    true_fraction = truth[1] / sum(truth)
    swapped_fraction = swapped[1] / sum(swapped)
    gap = 100.0 * abs(true_fraction - swapped_fraction)
    print(f'Contaminant share of agonist-bound receptors: {true_fraction:.0%} vs {swapped_fraction:.0%}; gap={gap:.1f} percentage points')
    assert isclose(gap, 80.0)
    true_remaining = response(1.0, (truth[0], 0.0))
    swapped_remaining = response(1.0, (swapped[0], 0.0))
    print(f'Predicted activity after contaminant removal: {true_remaining:.3f} vs {swapped_remaining:.3f}')
    assert isclose(abs(true_remaining - swapped_remaining), 0.4)


if __name__ == '__main__':
    main()
