from math import exp, hypot, log, sqrt


def state(t, initial, coupling):
    # Exact solution of x_i' = -x_i + coupling * (x_j - x_i).
    x, y = initial
    mean = (x + y) / 2 * exp(-t)
    difference = (x - y) / 2 * exp((-1 - 2 * coupling) * t)
    return mean + difference, mean - difference


def main():
    horizon = 6.0
    reference = -1.0
    candidate = 0.5
    initial_states = [(1.01, 0.99), (0.01, -0.01), (-1.01, -0.99)]
    max_mean_error = 0.0
    for initial in initial_states:
        for step in range(61):
            t = step / 10
            truth = state(t, initial, reference)
            prediction = state(t, initial, candidate)
            error = abs(sum(truth) - sum(prediction)) / 2
            max_mean_error = max(max_mean_error, error)

    initial = initial_states[0]
    truth = state(horizon, initial, reference)
    prediction = state(horizon, initial, candidate)
    initial_gap = abs(initial[0] - initial[1])
    true_rate = log(abs(truth[0] - truth[1]) / initial_gap) / horizon
    predicted_rate = log(abs(prediction[0] - prediction[1]) / initial_gap) / horizon
    node_rmse = hypot(truth[0] - prediction[0], truth[1] - prediction[1]) / sqrt(2)
    print(f'Maximum population-mean error over 183 comparisons: {max_mean_error:.3e}')
    print(f'Transverse growth rates: reference {true_rate:+.6f}, candidate {predicted_rate:+.6f}')
    print(f'Node-level RMSE at t={horizon:g}: {node_rmse:.6f}')
    assert max_mean_error < 1e-12
    assert abs(true_rate - 1) < 1e-8 and abs(predicted_rate + 2) < 1e-8
    assert node_rmse > 4
    print('Identical mean dynamics do not certify transverse stability.')


if __name__ == '__main__':
    main()
