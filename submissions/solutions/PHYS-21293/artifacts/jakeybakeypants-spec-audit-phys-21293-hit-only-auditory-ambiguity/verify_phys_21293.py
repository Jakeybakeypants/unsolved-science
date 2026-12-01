from random import Random
from statistics import NormalDist, mean


def main():
    rng = Random(21293)
    normal = NormalDist()
    levels = (0, 1, 2)
    models = ((2, 2), (0, 0))  # Sensitivity offset and decision criterion
    n = 20000
    trials = [(level, rng.gauss(0, 1)) for level in levels for _ in range(n)]
    outcomes = []
    predictions = []
    for offset, criterion in models:
        outcomes.append([int(z + level + offset > criterion) for level, z in trials])
        predictions.append([normal.cdf(level + offset - criterion) for level, _ in trials])

    assert outcomes[0] == outcomes[1]
    assert predictions[0] == predictions[1]
    baseline_brier = mean((0.5 - y) ** 2 for y in outcomes[0])
    scores = [mean((p - y) ** 2 for p, y in zip(probs, outcomes[0])) for probs in predictions]
    false_alarms = [normal.cdf(-criterion) for _, criterion in models]
    dprime_at_min_level = [offset + levels[0] for offset, _ in models]
    assert scores[0] == scores[1] and baseline_brier - scores[0] > 0.10
    assert false_alarms[1] - false_alarms[0] > 0.47
    assert dprime_at_min_level == [2, 0]

    print(f'Signal-present trials: {len(trials)}; model decision disagreements: 0')
    print('Exact hit curves for both models:', [round(normal.cdf(x), 6) for x in levels])
    print(f'Hit-only Brier: baseline={baseline_brier:.6f}, model A={scores[0]:.6f}, model B={scores[1]:.6f}')
    print(f'Exact catch-trial false-alarm rates: A={false_alarms[0]:.6f}, B={false_alarms[1]:.6f}')
    print(f'Sensitivity at lowest level: A d-prime={dprime_at_min_level[0]}, B d-prime={dprime_at_min_level[1]}')


if __name__ == '__main__':
    main()
