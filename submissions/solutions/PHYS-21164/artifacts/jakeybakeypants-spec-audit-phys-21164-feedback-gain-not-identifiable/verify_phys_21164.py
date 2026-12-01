from math import sqrt
from random import Random


def simulate(a, k, disturbances, sensor_on=True):
    x = 0.0
    trajectory = []
    gain = k if sensor_on else 0.0
    for d in disturbances:
        # With intact sensing, s = x and x_next = a*x - k*s + d.
        x = (a - gain) * x + d
        trajectory.append(x)
    return trajectory


def rmse(predicted, reference):
    return sqrt(sum((p - r) ** 2 for p, r in zip(predicted, reference)) / len(reference))


def main():
    rng = Random(21164)
    kicks = [rng.uniform(-0.01, 0.01) for _ in range(256)]
    feedback = (1.25, 0.875)
    no_feedback = (0.375, 0.0)
    illustrative_baseline = (0.5, 0.0)
    reference = simulate(*feedback, kicks)
    null_prediction = simulate(*no_feedback, kicks)
    baseline_error = rmse(simulate(*illustrative_baseline, kicks), reference)
    null_error = rmse(null_prediction, reference)
    assert reference == null_prediction
    assert null_error == 0.0 < baseline_error
    print(f'Intact synthetic benchmark: feedback RMSE = {rmse(reference, reference):.9g}')
    print(f'Intact synthetic benchmark: zero-feedback RMSE = {null_error:.9g}')
    print(f'Intact synthetic benchmark: illustrative baseline RMSE = {baseline_error:.9g}')
    print('Exact equivalence for every intact disturbance sequence: both a - k values are 0.375.')

    pulse = [0.01] + [0.0] * 8
    intact_final = simulate(*feedback, pulse)[-1]
    feedback_off = simulate(*feedback, pulse, sensor_on=False)[-1]
    null_off = simulate(*no_feedback, pulse, sensor_on=False)[-1]
    ratio = feedback_off / null_off
    assert null_off == intact_final
    assert ratio > 15000
    print(f'Eight strides after a 0.01 kick, intact final deviation (both): {intact_final:.9g}')
    print(f'Sensor off, feedback model final deviation: {feedback_off:.9g}')
    print(f'Sensor off, zero-feedback model final deviation: {null_off:.9g}')
    print(f'Sensor-off predictions differ by a factor of {ratio:.3f}.')


if __name__ == '__main__':
    main()
