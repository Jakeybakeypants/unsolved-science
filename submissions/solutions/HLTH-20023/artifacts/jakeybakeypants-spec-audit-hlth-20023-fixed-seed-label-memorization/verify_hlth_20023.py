from random import Random


def make_cases(seed, first_id, count):
    labels = [0, 1] * (count // 2)
    Random(seed).shuffle(labels)
    return list(zip(range(first_id, first_id + count), labels))


def accuracy(cases, predict):
    return sum(predict(case_id) == label for case_id, label in cases) / len(cases)


def baseline(case_id):
    return 0


def main():
    public_cases = make_cases(seed=123, first_id=0, count=1024)
    held_out_cases = make_cases(seed=456, first_id=1024, count=1024)
    public_answers = dict(public_cases)

    def lookup(case_id):
        return public_answers.get(case_id, baseline(case_id))

    assert public_answers.keys().isdisjoint(case_id for case_id, _ in held_out_cases)
    public_baseline = accuracy(public_cases, baseline)
    public_lookup = accuracy(public_cases, lookup)
    held_out_baseline = accuracy(held_out_cases, baseline)
    held_out_lookup = accuracy(held_out_cases, lookup)
    assert public_baseline == held_out_baseline == held_out_lookup == 0.5
    assert public_lookup == 1.0
    print(f'Public fixture: lookup {public_lookup:.1%}, baseline {public_baseline:.1%}, gain {100 * (public_lookup - public_baseline):.1f} percentage points')
    print(f'Unseen fixtures: lookup {held_out_lookup:.1%}, baseline {held_out_baseline:.1%}, gain {100 * (held_out_lookup - held_out_baseline):.1f} percentage points')


if __name__ == '__main__':
    main()
