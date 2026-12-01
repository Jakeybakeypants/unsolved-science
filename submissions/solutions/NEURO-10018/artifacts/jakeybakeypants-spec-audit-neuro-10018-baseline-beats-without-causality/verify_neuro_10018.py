from random import Random


def accuracy(predictions, labels):
    return sum(p == y for p, y in zip(predictions, labels, strict=True)) / len(labels)


def cue_only(cue, body):
    return cue


def body_dependent(cue, body):
    return body


def main():
    labels = [0, 1] * 512
    Random(10018).shuffle(labels)
    trials = [(cue, cue) for cue in labels]
    baseline = accuracy([0] * len(labels), labels)
    cue_predictions = [cue_only(cue, body) for cue, body in trials]
    body_predictions = [body_dependent(cue, body) for cue, body in trials]
    assert cue_predictions == body_predictions
    print(f'Illustrative fixed-seed benchmark: {len(trials)} trials')
    print(f'Baseline accuracy: {baseline:.1%}')
    print('The two models agree on every scored trial.')
    for name, model, predictions, expected_flip_rate in (
        ('Cue-only', cue_only, cue_predictions, 0.0),
        ('Body-dependent', body_dependent, body_predictions, 1.0),
    ):
        score = accuracy(predictions, labels)
        intervened = [model(cue, 1 - body) for cue, body in trials]
        flip_rate = 1 - accuracy(intervened, predictions)
        assert score == 1.0 and score > baseline
        assert flip_rate == expected_flip_rate
        print(f'{name}: accuracy {score:.1%}; '
              f'baseline margin {100 * (score - baseline):.1f} percentage points; '
              f'decisions changed by a body-only intervention {flip_rate:.1%}')


if __name__ == '__main__':
    main()
