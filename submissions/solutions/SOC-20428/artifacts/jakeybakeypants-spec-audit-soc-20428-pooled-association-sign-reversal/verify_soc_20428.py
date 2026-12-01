from math import erfc, isclose, sqrt

# Each row is one publication period. The columns count documents:
# MNE and challenge, MNE only, challenge only, neither.
confounded = ((56, 24, 16, 4), (4, 16, 24, 56))
positive = ((41, 9, 31, 19), (19, 31, 9, 41))


def pool(rows):
    return tuple(sum(column) for column in zip(*rows))


def challenge_rate_gap(row):
    both, mne_only, challenge_only, neither = row
    return both / (both + mne_only) - challenge_only / (challenge_only + neither)


def period_margins(rows):
    return tuple((sum(row), row[0] + row[2]) for row in rows)


def pearson_test(row):
    a, b, c, d = row
    chi_square = sum(row) * (a * d - b * c) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))
    return chi_square, erfc(sqrt(chi_square / 2))


def main():
    pooled = pool(confounded)
    assert pooled == pool(positive) == (60, 40, 40, 60)
    assert period_margins(confounded) == period_margins(positive) == ((100, 72), (100, 28))
    chi_square, p_value = pearson_test(pooled)
    assert isclose(challenge_rate_gap(pooled), 0.20)
    assert isclose(chi_square, 8.0) and p_value < 0.005
    print(f'Both corpora: pooled table {pooled}, gap {100 * challenge_rate_gap(pooled):+.1f} pp, Pearson chi-square {chi_square:.1f}, p={p_value:.6f}')
    print(f'Both corpora: (documents, challenge-tagged) by period {period_margins(confounded)}')
    for name, corpus, expected in (('Confounded corpus', confounded, -0.10), ('Positive corpus', positive, 0.20)):
        gaps = tuple(challenge_rate_gap(row) for row in corpus)
        standardized = sum(gaps) / len(gaps)
        assert all(isclose(gap, expected) for gap in gaps)
        assert isclose(standardized, expected)
        print(f'{name}: period 1 {100 * gaps[0]:+.1f} pp, period 2 {100 * gaps[1]:+.1f} pp, equal-period standardized {100 * standardized:+.1f} pp')


if __name__ == '__main__':
    main()
