from itertools import product


def observables(model, group, u, v, e, w):
    h = group + u + v
    if model == 'causal':
        y = h + e + w
    else:
        y = group + 2 * u
    return h, y


def moments(model, group):
    # The last four inputs are independent standard normal variables.
    zero = (0, 0, 0, 0)
    mean = observables(model, group, *zero)
    columns = []
    for i in range(4):
        basis = tuple(int(j == i) for j in range(4))
        point = observables(model, group, *basis)
        columns.append(tuple(p - m for p, m in zip(point, mean)))
    covariance = tuple(
        tuple(sum(c[i] * c[j] for c in columns) for j in range(2))
        for i in range(2)
    )
    return mean, covariance


def intervened_mean(model, group, h):
    # Replace the exposure equation with H = h and average the endpoint.
    # Each residual term has mean zero.
    return h if model == 'causal' else group


def main():
    for group in (0, 1):
        a = moments('causal', group)
        b = moments('confounded', group)
        assert a == b == ((group, group), ((2, 2), (2, 4)))
        print(f'Group {group}: both observed Gaussian laws have mean {a[0]} and covariance {a[1]}')
    for model, group in product(('causal', 'confounded'), (0, 1)):
        mean, covariance = moments(model, group)
        slope = covariance[0][1] / covariance[0][0]
        mse = covariance[1][1] - covariance[0][1] ** 2 / covariance[0][0]
        effect = intervened_mean(model, group, 1) - intervened_mean(model, group, 0)
        assert (slope, mse, effect) == (1, 2, int(model == 'causal'))
        print(f'{model}, group {group}: observational slope={slope:g}, optimal prediction MSE={mse:g}, intervention contrast={effect}')
    print('Exact agreement on the observed law; disagreement of 1 endpoint unit on the intervention contrast.')


if __name__ == '__main__':
    main()
