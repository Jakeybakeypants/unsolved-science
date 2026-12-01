from fractions import Fraction
from math import log


def generator(clockwise, counterclockwise):
    return [
        [-(clockwise + counterclockwise) if i == j else
         clockwise if (j - i) % 3 == 1 else counterclockwise
         for j in range(3)]
        for i in range(3)
    ]


def observables(generator_matrix, occupancy):
    for j in range(3):
        assert sum(occupancy[i] * generator_matrix[i][j] for i in range(3)) == 0
    activity = -sum(occupancy[i] * generator_matrix[i][i] for i in range(3))
    currents = []
    entropy_production = 0.0
    for i in range(3):
        j = (i + 1) % 3
        forward = occupancy[i] * generator_matrix[i][j]
        backward = occupancy[j] * generator_matrix[j][i]
        current = forward - backward
        currents.append(current)
        entropy_production += float(current) * log(forward / backward)
    return activity, currents, entropy_production


def occupancy_mse(prediction, target):
    return sum((p - t) ** 2 for p, t in zip(prediction, target)) / len(target)


def main():
    target = (Fraction(1, 3),) * 3
    illustrative_baseline = (Fraction(1, 2), Fraction(1, 4), Fraction(1, 4))
    baseline_score = occupancy_mse(illustrative_baseline, target)
    model_score = occupancy_mse(target, target)
    equilibrium = observables(generator(5, 5), target)
    driven = observables(generator(9, 1), target)
    assert baseline_score == Fraction(1, 72) and model_score == 0
    assert equilibrium[0] == driven[0] == 10
    assert equilibrium[1] == [0, 0, 0] and equilibrium[2] == 0
    assert driven[1] == [Fraction(8, 3)] * 3 and driven[2] > 17
    print('Illustrative occupancy MSE, baseline:', baseline_score, 'both models:', model_score)
    for label, (activity, currents, entropy) in [('Equilibrium', equilibrium), ('Driven', driven)]:
        print(f'{label}: jump activity {activity}, oriented edge currents '
              f'{[str(current) for current in currents]}, entropy production {entropy:.6f}')


if __name__ == '__main__':
    main()
