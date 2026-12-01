from collections import Counter, defaultdict
from random import Random


def make_cohort(specimen_ids, seed):
    rng = Random(seed)
    rows = []
    for morphology in range(64):
        common_label = morphology % 2
        labels = [common_label] * 3 + [1 - common_label]
        rng.shuffle(labels)
        for offset, label in enumerate(labels):
            rows.append((specimen_ids[4 * morphology + offset], morphology, label))
    rng.shuffle(rows)
    return rows


def accuracy(rows, predict):
    return sum(predict(specimen_id, morphology) == label
               for specimen_id, morphology, label in rows) / len(rows)


def morphology_accuracy_ceiling(rows):
    label_counts = defaultdict(Counter)
    for _, morphology, label in rows:
        label_counts[morphology][label] += 1
    assert all(sorted(counts.values()) == [1, 3] for counts in label_counts.values())
    return sum(max(counts.values()) for counts in label_counts.values()) / len(rows)


def main():
    specimen_ids = Random(9481).sample(range(1_000_000), 512)
    public = make_cohort(specimen_ids[:256], 1729)
    held_out = make_cohort(specimen_ids[256:], 2718)
    lookup = {specimen_id: label for specimen_id, _, label in public}
    assert not any(specimen_id in lookup for specimen_id, _, _ in held_out)

    def baseline(specimen_id, morphology):
        return morphology % 2

    def memorizer(specimen_id, morphology):
        return lookup.get(specimen_id, 0)

    print('Synthetic fossil classification benchmark with a recoverable public cohort')
    for name, rows, expected_lookup in [('public', public, 1.0), ('held-out', held_out, 0.5)]:
        assert Counter(label for _, _, label in rows) == {0: 128, 1: 128}
        baseline_score = accuracy(rows, baseline)
        lookup_score = accuracy(rows, memorizer)
        ceiling = morphology_accuracy_ceiling(rows)
        assert baseline_score == ceiling == 0.75
        assert lookup_score == expected_lookup
        print(f'{name}: n={len(rows)}, baseline={baseline_score:.1%}, '
              f'ID-only lookup={lookup_score:.1%}, morphology-only ceiling={ceiling:.1%}, '
              f'lookup margin={100 * (lookup_score - baseline_score):+.1f} percentage points')


if __name__ == '__main__':
    main()
