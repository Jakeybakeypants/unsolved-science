from random import Random


COHORT_SIZE = 1000


def make_cohort(seed, first_id):
    labels = [0, 1] * (COHORT_SIZE // 2)
    Random(seed).shuffle(labels)
    return list(zip(range(first_id, first_id + COHORT_SIZE), labels))


def accuracy(predict, cohort):
    return sum(predict(case_id) == label for case_id, label in cohort) / len(cohort)


def main():
    # Illustrative protocol allowed by the published wording: the public
    # generator and evaluation seed make every scored label reconstructible.
    public_seed = 20753
    lookup = dict(make_cohort(public_seed, 0))
    scored_cohort = make_cohort(public_seed, 0)
    fresh_cohort = make_cohort(20754, COHORT_SIZE)

    def baseline(case_id):
        return 0

    def memorized(case_id):
        return lookup.get(case_id, 0)

    fixed_baseline = accuracy(baseline, scored_cohort)
    fixed_candidate = accuracy(memorized, scored_cohort)
    fresh_baseline = accuracy(baseline, fresh_cohort)
    fresh_candidate = accuracy(memorized, fresh_cohort)
    unseen_cases = sum(case_id not in lookup for case_id, _ in fresh_cohort)

    assert fixed_baseline == fresh_baseline == fresh_candidate == 0.5
    assert fixed_candidate == 1.0
    assert unseen_cases == COHORT_SIZE
    print(f'Public fixed cohort ({len(scored_cohort)} cases): baseline {fixed_baseline:.1%}, lookup {fixed_candidate:.1%}, gain {100 * (fixed_candidate - fixed_baseline):.1f} percentage points')
    print(f'Fresh cohort ({unseen_cases} unseen cases): baseline {fresh_baseline:.1%}, lookup {fresh_candidate:.1%}, gain {100 * (fresh_candidate - fresh_baseline):.1f} percentage points')


if __name__ == '__main__':
    main()
