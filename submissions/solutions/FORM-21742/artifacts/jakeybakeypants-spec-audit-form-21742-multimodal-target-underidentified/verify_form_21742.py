from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product


def marginal(rows, columns):
    counts = Counter(tuple(row[column] for column in columns) for row in rows)
    return {key: Fraction(count, len(rows)) for key, count in counts.items()}


def bayes_accuracy(rows, features):
    label_counts = defaultdict(Counter)
    for row in rows:
        observation = tuple(row[column] for column in features)
        label_counts[observation][row[2]] += 1
    return Fraction(sum(max(counts.values()) for counts in label_counts.values()), len(rows))


def main():
    inputs = list(product(range(2), repeat=2))
    xor_rows = [(a, b, a ^ b) for a, b in inputs]
    independent_rows = [(a, b, y) for a, b in inputs for y in range(2)]
    pairs = list(combinations(range(3), 2))
    matching_pairs = sum(marginal(xor_rows, pair) == marginal(independent_rows, pair) for pair in pairs)
    assert matching_pairs == 3
    print(f'Identical pairwise probability tables: {matching_pairs}/{len(pairs)}')
    gains = []
    for name, rows in [('XOR label', xor_rows), ('Independent label', independent_rows)]:
        first = bayes_accuracy(rows, (0,))
        second = bayes_accuracy(rows, (1,))
        fused = bayes_accuracy(rows, (0, 1))
        gain = fused - max(first, second)
        gains.append(gain)
        assert (first, second) == (Fraction(1, 2), Fraction(1, 2))
        print(f'{name}: single-modality accuracies {first} and {second}, fused accuracy {fused}, fusion gain {gain}')
    assert gains == [Fraction(1, 2), Fraction(0)]
    print(f'Exact gap between fusion gains: {gains[0] - gains[1]} (50 percentage points)')


if __name__ == '__main__':
    main()
