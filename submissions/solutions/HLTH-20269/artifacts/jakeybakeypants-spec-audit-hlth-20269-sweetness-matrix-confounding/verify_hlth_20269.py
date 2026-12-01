def mean(values):
    return sum(values) / len(values)


def rating(compound, matrix, compound_effect, matrix_effect):
    return 5 + compound_effect * compound + matrix_effect * matrix


def observations(cells, offsets, world):
    return [(compound, matrix, rating(compound, matrix, *world) + offset)
            for compound, matrix in cells for offset in offsets]


def mse(rows, predict):
    return mean([(value - predict(compound, matrix)) ** 2
                 for compound, matrix, value in rows])


def main():
    worlds = [(2, 0), (-2, 4)]
    observed = [(0, 0), (1, 1)]
    crossed = [(0, 1), (1, 0)]
    training = observations(observed, [-0.5, 0.5], worlds[0])
    held_out = observations(observed, [-0.25, 0.25], worlds[0])
    assert training == observations(observed, [-0.5, 0.5], worlds[1])
    assert held_out == observations(observed, [-0.25, 0.25], worlds[1])

    pooled_mean = mean([value for _, _, value in training])
    matrix_means = {matrix: mean([value for _, label, value in training
                                 if label == matrix]) for matrix in (0, 1)}
    baseline_mse = mse(held_out, lambda compound, matrix: pooled_mean)
    shortcut_mse = mse(held_out, lambda compound, matrix: matrix_means[matrix])
    assert (baseline_mse, shortcut_mse) == (1.0625, 0.0625)

    contrasts = [tuple(rating(1, matrix, *world) - rating(0, matrix, *world)
                       for matrix in (0, 1)) for world in worlds]
    assert contrasts == [(2, 2), (-2, -2)]
    crossed_mse = mse(observations(crossed, [0], worlds[1]),
                      lambda compound, matrix: rating(compound, matrix, *worlds[0]))
    assert crossed_mse == 16

    print('Both worlds generate identical training and fixed holdout rows.')
    print(f'Holdout MSE: pooled baseline={baseline_mse:.4f}, matrix-only={shortcut_mse:.4f}, improvement={1 - shortcut_mse / baseline_mse:.2%}')
    print(f'Within-matrix B minus A contrasts in matrices 0 and 1: {contrasts}')
    print(f'Crossed-cell MSE when using world 1 predictions in world 2: {crossed_mse:.2f}')


if __name__ == '__main__':
    main()
