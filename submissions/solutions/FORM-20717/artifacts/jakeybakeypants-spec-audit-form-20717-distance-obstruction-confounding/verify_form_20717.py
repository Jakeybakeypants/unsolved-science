def path_loss(log_distance, obstruction_count, exponent, obstruction_loss):
    return 40 + 10 * exponent * log_distance + obstruction_loss * obstruction_count


def predict(design, model):
    return tuple(path_loss(x, k, *model) for x, k in design)


def squared_error(predictions, observations):
    return sum((predicted - observed) ** 2 for predicted, observed in zip(predictions, observations, strict=True))


def contrast_determinant(first, second):
    return first[0] * second[1] - first[1] * second[0]


def main():
    # x encodes an exact distance ratio d/d0 = 10**x. All losses use integer dB.
    training = ((0, 0), (1, 1), (2, 2), (3, 3))
    observations = (40, 80, 120, 160)
    reference = (2, 20)
    alternative = (3, 10)

    training_errors = []
    for exponent in (1, 2, 3, 4):
        obstruction_loss = 40 - 10 * exponent
        error = squared_error(predict(training, (exponent, obstruction_loss)), observations)
        training_errors.append(error)
        print(f'n={exponent}, obstruction loss={obstruction_loss} dB: training SSE={error} dB^2')
    assert training_errors == [0, 0, 0, 0]

    crossed = ((3, 0), (0, 3))
    reference_losses = predict(crossed, reference)
    alternative_losses = predict(crossed, alternative)
    differences = tuple(other - base for base, other in zip(reference_losses, alternative_losses, strict=True))
    assert reference_losses == (100, 100)
    assert alternative_losses == (130, 70)
    assert differences == (30, -30)
    crossed_error = squared_error(alternative_losses, reference_losses)
    assert crossed_error == 1800
    print(f'Crossed scenarios {crossed}: reference={reference_losses} dB, alternative={alternative_losses} dB')
    print(f'Crossed differences={differences} dB, SSE={crossed_error} dB^2 against synthetic reference')
    print(f'A 30 dB loss difference gives a {10 ** (abs(differences[0]) // 10)}-fold received-power ratio at fixed transmit power')

    # The training design includes (0, 0), so its slope contrasts are the design rows themselves.
    assert all(contrast_determinant(first, second) == 0 for first in training for second in training)
    determinant = contrast_determinant(*crossed)
    assert determinant == 9
    print(f'Training slope-contrast determinants are all zero. Crossed determinant={determinant}.')


if __name__ == '__main__':
    main()
