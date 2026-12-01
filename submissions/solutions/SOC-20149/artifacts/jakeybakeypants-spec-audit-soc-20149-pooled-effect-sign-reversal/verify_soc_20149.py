from fractions import Fraction as F


def pooled_counts(rows):
    return tuple(sum(row[i] for row in rows) for i in range(4))


def difference(counts):
    successes_exposed, exposed, successes_control, control = counts
    return F(successes_exposed, exposed) - F(successes_control, control)


def main():
    # Each row represents a pre-exposure firm stratum. Columns give
    # exposed successes, exposed total, control successes, and control total.
    harmful = ((56, 80, 16, 20), (4, 20, 24, 80))
    beneficial = ((48, 80, 8, 20), (12, 20, 32, 80))
    assert pooled_counts(harmful) == pooled_counts(beneficial) == (60, 100, 40, 100)
    for label, rows, expected in (
        ('harmful', harmful, F(-1, 10)),
        ('beneficial', beneficial, F(1, 5)),
    ):
        pooled = difference(pooled_counts(rows))
        by_stratum = tuple(difference(row) for row in rows)
        standardized = sum(by_stratum) / len(by_stratum)
        assert pooled == F(1, 5)
        assert by_stratum == (expected, expected)
        assert standardized == expected
        print(f'{label}: pooled = {100 * float(pooled):+.0f} pp, '
              f'within each stratum = {100 * float(expected):+.0f} pp, '
              f'equal-weight standardized = {100 * float(standardized):+.0f} pp')
    print('Identical pooled success counts permit opposite standardized conclusions.')


if __name__ == '__main__':
    main()
