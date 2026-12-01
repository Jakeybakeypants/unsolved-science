from itertools import product
from random import Random


def brier_score(predictions, labels):
    assert len(predictions) == len(labels)
    return sum((p - y) ** 2 for p, y in zip(predictions, labels)) / len(labels)


def main():
    case_count = 8
    public_rng = Random(20458)
    public_labels = tuple(public_rng.randrange(2) for _ in range(case_count))
    cached_predictions = dict(enumerate(public_labels))
    # Case IDs are row positions. The submission ignores all sensor inputs.
    lookup = tuple(cached_predictions[row] for row in range(case_count))
    baseline = (0.5,) * case_count
    public_lookup = brier_score(lookup, public_labels)
    public_baseline = brier_score(baseline, public_labels)

    # Enumerate every independent relabeling of the same row positions.
    # This is an exact average over fair binary labels, with no sampling error.
    hidden_labels = tuple(product((0, 1), repeat=case_count))
    hidden_lookup = sum(brier_score(lookup, labels) for labels in hidden_labels) / len(hidden_labels)
    hidden_baseline = sum(brier_score(baseline, labels) for labels in hidden_labels) / len(hidden_labels)
    strict_wins = sum(brier_score(lookup, labels) < public_baseline for labels in hidden_labels)
    assert (public_lookup, public_baseline) == (0.0, 0.25)
    assert (hidden_lookup, hidden_baseline) == (0.5, 0.25)
    assert strict_wins == 9
    print(f'Public fixed suite Brier score: lookup={public_lookup:.2f}, baseline={public_baseline:.2f}')
    print(f'Across {len(hidden_labels)} hidden labelings: mean lookup={hidden_lookup:.2f}, baseline={hidden_baseline:.2f}')
    print(f'Lookup strictly beats baseline on {strict_wins}/{len(hidden_labels)} hidden labelings')


if __name__ == '__main__':
    main()
