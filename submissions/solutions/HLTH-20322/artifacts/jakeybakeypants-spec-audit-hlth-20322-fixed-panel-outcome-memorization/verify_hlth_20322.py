from random import Random


def make_cohort(seed, first_case_id):
    # Each pair contains a baseline prediction and a synthetic recovery label.
    pairs = [(0, 0)] * 150 + [(1, 1)] * 150
    pairs += [(0, 1)] * 50 + [(1, 0)] * 50
    Random(seed).shuffle(pairs)
    return [(case_id, prediction, outcome) for case_id, (prediction, outcome) in enumerate(pairs, first_case_id)]


def accuracy(cases, predict):
    return sum(predict(case_id, baseline) == outcome for case_id, baseline, outcome in cases) / len(cases)


def main():
    public_cases = make_cohort(seed=20322, first_case_id=0)
    fresh_cases = make_cohort(seed=20323, first_case_id=1000)
    public_labels = {case_id: outcome for case_id, _, outcome in public_cases}
    assert public_labels.keys().isdisjoint(case_id for case_id, _, _ in fresh_cases)

    def baseline_prediction(case_id, baseline):
        return baseline

    def lookup_prediction(case_id, baseline):
        return public_labels.get(case_id, 0)

    public_baseline = accuracy(public_cases, baseline_prediction)
    public_lookup = accuracy(public_cases, lookup_prediction)
    fresh_baseline = accuracy(fresh_cases, baseline_prediction)
    fresh_lookup = accuracy(fresh_cases, lookup_prediction)
    assert (public_baseline, public_lookup, fresh_baseline, fresh_lookup) == (0.75, 1.0, 0.75, 0.5)

    print('Synthetic binary recovery benchmark with 400 cases per panel')
    print(f'Public fixed panel: baseline {public_baseline:.1%}, lookup {public_lookup:.1%}')
    print(f'Fresh disjoint panel: baseline {fresh_baseline:.1%}, lookup {fresh_lookup:.1%}')
    print(f'Public gain: {100 * (public_lookup - public_baseline):+.1f} percentage points')
    print(f'Fresh gain: {100 * (fresh_lookup - fresh_baseline):+.1f} percentage points')


if __name__ == '__main__':
    main()
