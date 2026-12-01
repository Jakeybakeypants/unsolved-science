from random import Random


def cohort(start, size, rng):
    labels = [0, 1] * (size // 2)
    rng.shuffle(labels)
    return dict(zip(range(start, start + size), labels))


def accuracy(outcomes, predict):
    return sum(predict(case_id) == outcome for case_id, outcome in outcomes.items()) / len(outcomes)


def main():
    original = cohort(0, 128, Random(20713))
    repeat = cohort(0, 128, Random(20713))
    unseen = cohort(128, 128, Random(20714))
    reversed_unseen = {case_id: 1 - outcome for case_id, outcome in unseen.items()}
    # The submitted predictions contain only case IDs and bits.
    answers = dict(original)
    answers.update(unseen)
    lookup = lambda case_id: answers.get(case_id, 0)
    baseline = lambda case_id: 0
    fixed_score = accuracy(repeat, lookup)
    fixed_baseline = accuracy(repeat, baseline)
    unseen_a = accuracy(unseen, lookup)
    unseen_b = accuracy(reversed_unseen, lookup)
    assert original == repeat
    assert not (original.keys() & unseen.keys())
    assert fixed_score == 1.0 and fixed_baseline == 0.5
    assert unseen_a == 1.0 and unseen_b == 0.0
    assert accuracy(unseen, baseline) == accuracy(reversed_unseen, baseline) == 0.5
    print(f'Synthetic fixed-seed benchmark: lookup {fixed_score:.1%}, baseline {fixed_baseline:.1%}, gain {fixed_score - fixed_baseline:.1%} in percentage points')
    print(f'Disjoint cohort with identical case IDs across two outcome scenarios: lookup {unseen_a:.1%} or {unseen_b:.1%}, baseline 50.0% in both')
    print('Both scenarios have the same 128 public outcomes and balanced labels in each cohort.')


if __name__ == '__main__':
    main()
