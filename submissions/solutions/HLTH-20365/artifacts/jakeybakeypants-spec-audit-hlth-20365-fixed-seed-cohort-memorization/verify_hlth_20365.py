from fractions import Fraction
from random import Random


def make_cohort(record_ids, seed):
    rng = Random(seed)
    rows = []
    for stratum, event_count in enumerate((100, 300)):
        labels = [1] * event_count + [0] * (500 - event_count)
        rng.shuffle(labels)
        ids = record_ids[stratum * 500 : (stratum + 1) * 500]
        rows.extend((record_id, stratum, label) for record_id, label in zip(ids, labels))
    rng.shuffle(rows)
    return rows


def brier(predict, rows):
    # Predictions are integer multiples of one fifth.
    squared_error = sum(
        (predict(record_id, stratum) - 5 * label) ** 2
        for record_id, stratum, label in rows
    )
    return Fraction(squared_error, 25 * len(rows))


def baseline(record_id, stratum):
    return (1, 3)[stratum]


def main():
    record_ids = list(range(2000))
    Random(20365).shuffle(record_ids)
    public = make_cohort(record_ids[:1000], 123)
    holdout = make_cohort(record_ids[1000:], 456)
    lookup = {record_id: 5 * label for record_id, _, label in public}
    assert all(record_id not in lookup for record_id, _, _ in holdout)

    def memorizer(record_id, stratum):
        return lookup.get(record_id, 2)

    public_base = brier(baseline, public)
    public_memo = brier(memorizer, public)
    holdout_base = brier(baseline, holdout)
    holdout_memo = brier(memorizer, holdout)
    assert public_base == holdout_base == Fraction(1, 5)
    assert public_memo == 0
    assert holdout_memo == Fraction(6, 25)
    print('Synthetic parastomal hernia risk benchmark, lower Brier is better')
    print(f'Public cohort (n=1000): baseline {float(public_base):.3f}, memorizer {float(public_memo):.3f}')
    print(f'Unseen cohort (n=1000): baseline {float(holdout_base):.3f}, memorizer {float(holdout_memo):.3f}')
    print(f'Brier skill relative to baseline: public {float(1 - public_memo / public_base):+.0%}, unseen {float(1 - holdout_memo / holdout_base):+.0%}')


if __name__ == '__main__':
    main()
