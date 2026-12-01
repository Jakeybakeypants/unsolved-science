from random import Random


def make_cohort(case_ids, seed):
    labels = [0, 1] * (len(case_ids) // 2)
    Random(seed).shuffle(labels)
    return list(zip(case_ids, labels))


def accuracy(cohort, predict):
    return sum(predict(case_id) == label for case_id, label in cohort) / len(cohort)


def baseline(case_id):
    return 0


def main():
    size = 1000
    case_ids = Random(20562).sample(range(10**9), 2 * size)
    public = make_cohort(case_ids[:size], seed=31)
    held_out = make_cohort(case_ids[size:], seed=73)
    lookup = dict(public)
    assert set(lookup).isdisjoint(case_id for case_id, _ in held_out)

    def candidate(case_id):
        return lookup.get(case_id, baseline(case_id))

    public_baseline = accuracy(public, baseline)
    public_candidate = accuracy(public, candidate)
    held_baseline = accuracy(held_out, baseline)
    held_candidate = accuracy(held_out, candidate)
    assert (public_baseline, public_candidate) == (0.5, 1.0)
    assert (held_baseline, held_candidate) == (0.5, 0.5)
    print('Illustrative benchmark permitted by the written criteria')
    print(f'Public fixed-seed cohort (n={size}): baseline={public_baseline:.1%}, candidate={public_candidate:.1%}')
    print(f'Disjoint held-out cohort (n={size}): baseline={held_baseline:.1%}, candidate={held_candidate:.1%}')
    print(f'Accuracy gain: public={100 * (public_candidate - public_baseline):.1f} percentage points, held-out={100 * (held_candidate - held_baseline):.1f} percentage points')


if __name__ == '__main__':
    main()
