from fractions import Fraction

# Each row gives resolution status, viability without resolution,
# viability with resolution, and the number of banks.
negative_effect = (
    (0, 0, 0, 40),
    (0, 1, 0, 10),
    (1, 1, 0, 10),
    (1, 1, 1, 40),
)
positive_effect = (
    (0, 0, 1, 40),
    (0, 1, 1, 10),
    (1, 0, 0, 10),
    (1, 0, 1, 40),
)


def observed_counts(population):
    counts = {(status, viable): 0 for status in (0, 1) for viable in (0, 1)}
    for status, without, with_resolution, count in population:
        observed_viability = (without, with_resolution)[status]
        counts[status, observed_viability] += count
    return counts


def average_effect(population):
    total = sum(row[3] for row in population)
    return Fraction(sum(count * (with_resolution - without)
                        for _, without, with_resolution, count in population), total)


def main():
    observed = observed_counts(negative_effect)
    assert observed == observed_counts(positive_effect)
    treated = observed[1, 0] + observed[1, 1]
    untreated = observed[0, 0] + observed[0, 1]
    difference = Fraction(observed[1, 1], treated) - Fraction(observed[0, 1], untreated)
    observed_effect_sum = observed[1, 1] - observed[0, 1]
    total = treated + untreated
    lower = Fraction(observed_effect_sum - treated, total)
    upper = Fraction(observed_effect_sum + untreated, total)
    assert difference == Fraction(3, 5)
    assert average_effect(negative_effect) == lower == Fraction(-1, 5)
    assert average_effect(positive_effect) == upper == Fraction(4, 5)
    print('Identical observed counts (status, viability):', observed)
    print('Exact observed viability difference:', difference)
    print('Sharp causal bounds with unrestricted missing potential outcomes:', lower, upper)
    print('Both endpoints are attained by populations with identical observations.')


if __name__ == '__main__':
    main()
