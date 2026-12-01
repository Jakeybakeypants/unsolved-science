from random import Random


def make_survey(seed, plots_per_habitat):
    rng = Random(seed)
    labels = []
    for habitat in (0, 1):
        outcomes = [habitat] * plots_per_habitat
        for index in rng.sample(range(plots_per_habitat), plots_per_habitat // 4):
            outcomes[index] = 1 - habitat
        labels.extend(outcomes)
    return labels


def accuracy(predictions, labels):
    return sum(prediction == label for prediction, label in zip(predictions, labels, strict=True)) / len(labels)


def main():
    plots_per_habitat = 20000
    public_labels = make_survey(20502, plots_per_habitat)
    held_out_labels = make_survey(73091, plots_per_habitat)
    habitat_baseline = [0] * plots_per_habitat + [1] * plots_per_habitat
    lookup = dict(enumerate(public_labels))
    predictions = [lookup[plot_id] for plot_id in range(len(public_labels))]
    public_baseline = accuracy(habitat_baseline, public_labels)
    held_out_baseline = accuracy(habitat_baseline, held_out_labels)
    public_score = accuracy(predictions, make_survey(20502, plots_per_habitat))
    held_out_score = accuracy(predictions, held_out_labels)
    expected_held_out = (3 / 4) ** 2 + (1 / 4) ** 2
    print('Illustrative insect occupancy benchmark with stable plot IDs')
    print(f'Public-seed replay: lookup {public_score:.2%}, baseline {public_baseline:.2%}, margin {(public_score - public_baseline) * 100:+.2f} percentage points')
    print(f'Independent survey: lookup {held_out_score:.2%}, baseline {held_out_baseline:.2%}, margin {(held_out_score - held_out_baseline) * 100:+.2f} percentage points')
    print(f'Expected lookup accuracy on independent surveys: {expected_held_out:.2%}')
    assert public_score == 1.0 and public_baseline == held_out_baseline == 0.75
    assert abs(held_out_score - expected_held_out) < 0.02
    assert held_out_score < held_out_baseline


if __name__ == '__main__':
    main()
