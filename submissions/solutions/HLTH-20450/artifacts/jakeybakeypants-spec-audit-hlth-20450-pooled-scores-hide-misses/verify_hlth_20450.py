def metrics(rows):
    positives = sum(row[0] for row in rows)
    negatives = sum(row[1] for row in rows)
    true_positives = sum(row[2] for row in rows)
    false_positives = sum(row[3] for row in rows)
    true_negatives = negatives - false_positives
    return (true_positives / positives, true_negatives / negatives,
            (true_positives + true_negatives) / (positives + negatives))


def main():
    # Each row gives cases, noncases, true positives, and false positives.
    # Rows represent synthetic occupational and emergency exposure cohorts.
    baseline = [(90, 810, 63, 81), (20, 80, 14, 8)]
    all_missed = [(90, 810, 90, 45), (20, 80, 0, 4)]
    broad_coverage = [(90, 810, 72, 45), (20, 80, 18, 4)]
    for name, rows in [('Baseline', baseline), ('All missed', all_missed),
                       ('Broad coverage', broad_coverage)]:
        sensitivity, specificity, accuracy = metrics(rows)
        cases, _, detected, _ = rows[1]
        print(f'{name}: pooled sensitivity {sensitivity:.1%}, '
              f'specificity {specificity:.1%}, accuracy {accuracy:.1%}, '
              f'emergency cases detected {detected}/{cases}')
    assert all(score > base for score, base in zip(metrics(all_missed), metrics(baseline)))
    assert metrics(all_missed) == metrics(broad_coverage)
    assert all_missed[1][2] == 0 < baseline[1][2] < broad_coverage[1][2]


if __name__ == '__main__':
    main()
