from random import Random


def accuracy(predictions, labels):
    return sum(pred == label for pred, label in zip(predictions, labels, strict=True)) / len(labels)


def run_benchmark(seed):
    rows = [(index, index % 2) for index in range(100)]
    Random(seed).shuffle(rows)
    features, labels = zip(*rows)
    baseline = accuracy([0] * len(rows), labels)
    candidate = accuracy([value % 2 for value in features], labels)
    return tuple(rows), baseline, candidate


def main():
    outcomes = {present: run_benchmark(10096) for present in (False, True)}
    assert outcomes[False] == outcomes[True]
    for present, (_, baseline, candidate) in outcomes.items():
        assert baseline == 0.5 and candidate == 1.0
        print(f'Hypothetical mitochondrial presence: {present} | baseline: {baseline:.0%} | candidate: {candidate:.0%} | gain: {(candidate - baseline) * 100:.0f} percentage points')

    scores = [accuracy([answer, answer], tuple(outcomes)) for answer in (False, True)]
    assert max(scores) == 0.5
    print(f'Best accuracy of a definite answer based on the shared transcript across two equally weighted cases: {max(scores):.0%}')


if __name__ == '__main__':
    main()
