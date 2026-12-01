from fractions import Fraction


def population(unexposed_y1, exposed_y0):
    # Each row contains exposure and the two potential outcomes.
    groups = ((0, 20, unexposed_y1), (1, exposed_y0, 30))
    return [(a, int(i < n0), int(i < n1))
            for a, n0, n1 in groups for i in range(50)]


def observed_counts(rows):
    counts = [[0, 0], [0, 0]]
    for a, y0, y1 in rows:
        counts[a][y1 if a else y0] += 1
    return counts


def average_effect(rows):
    return Fraction(sum(y1 - y0 for _, y0, y1 in rows), len(rows))


def main():
    positive = population(35, 15)
    negative = population(10, 40)
    table = observed_counts(positive)
    assert table == observed_counts(negative) == [[30, 20], [20, 30]]
    observed = Fraction(table[1][1], sum(table[1])) - Fraction(table[0][1], sum(table[0]))
    effects = [average_effect(rows) for rows in (positive, negative)]
    assert observed == Fraction(1, 5)
    assert effects == [Fraction(3, 10), Fraction(-1, 5)]
    print(f'Identical observed counts, rows by exposure and columns by outcome: {table}')
    print(f'Observed risk difference in both populations: {observed:+.0%}' if False else f'Observed risk difference in both populations: {float(observed) * 100:+.0f} percentage points')
    for name, effect in zip(('A', 'B'), effects):
        print(f'Population {name} true average causal effect: {float(effect) * 100:+.0f} percentage points')
    print('The full observed exposure-outcome table leaves even the causal sign unidentified.')


if __name__ == '__main__':
    main()
