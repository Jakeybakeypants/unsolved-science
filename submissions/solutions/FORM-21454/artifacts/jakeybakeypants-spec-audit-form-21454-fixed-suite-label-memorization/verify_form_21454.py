from random import Random


def make_suite(case_ids, seed):
    outcomes = [(0, 0)] * 75 + [(1, 1)] * 75 + [(0, 1)] * 25 + [(1, 0)] * 25
    Random(seed).shuffle(outcomes)
    return [(case_id, signal, label) for case_id, (signal, label) in zip(case_ids, outcomes, strict=True)]


def correct_count(suite, predict):
    return sum(predict(case_id, signal) == label for case_id, signal, label in suite)


def main():
    case_ids = Random(41).sample(range(1_000_000), 400)
    public = make_suite(case_ids[:200], seed=71)
    holdout = make_suite(case_ids[200:], seed=97)
    public_labels = {case_id: label for case_id, _, label in public}
    assert public_labels.keys().isdisjoint(case_id for case_id, _, _ in holdout)

    def baseline(case_id, signal):
        return signal

    def lookup(case_id, signal):
        return public_labels.get(case_id, 0)

    scores = []
    for name, suite in [('public fixed-seed suite', public), ('disjoint holdout', holdout)]:
        baseline_correct = correct_count(suite, baseline)
        lookup_correct = correct_count(suite, lookup)
        scores.append((baseline_correct, lookup_correct))
        margin = 100 * (lookup_correct - baseline_correct) / len(suite)
        print(f'{name}: baseline {baseline_correct}/{len(suite)}, lookup {lookup_correct}/{len(suite)}, margin {margin:+.1f} percentage points')
    assert scores == [(150, 200), (150, 100)]
    print('A strict public-suite improvement reverses on fresh cases with the same label and signal proportions.')


if __name__ == '__main__':
    main()
