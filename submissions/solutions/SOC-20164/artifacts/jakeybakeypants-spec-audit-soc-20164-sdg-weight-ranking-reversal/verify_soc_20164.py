from fractions import Fraction


def rank_challenges(gaps, weights):
    assert all(weight > 0 for weight in weights)
    assert sum(weights) == 1
    scores = {
        name: sum(gap * weight for gap, weight in zip(values, weights, strict=True))
        for name, values in gaps.items()
    }
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)


def main():
    # Synthetic, equally scaled shortfalls for two candidate national challenges.
    # Larger values indicate greater shortfalls in both dimensions.
    gaps = {
        'A': (Fraction(9, 10), Fraction(1, 10)),
        'B': (Fraction(1, 10), Fraction(9, 10)),
    }
    first_weights = (Fraction(9, 10), Fraction(1, 10))
    second_weights = tuple(reversed(first_weights))
    first = rank_challenges(gaps, first_weights)
    second = rank_challenges(gaps, second_weights)
    assert first == [('A', Fraction(41, 50)), ('B', Fraction(9, 50))]
    assert second == [('B', Fraction(41, 50)), ('A', Fraction(9, 50))]
    assert rank_challenges(gaps, (Fraction(1, 2), Fraction(1, 2))) == [('A', Fraction(1, 2)), ('B', Fraction(1, 2))]
    for weights, ranking in ((first_weights, first), (second_weights, second)):
        scores = ', '.join(f'{name}={float(score):.2f}' for name, score in ranking)
        print(f'Weights ({float(weights[0]):.1f}, {float(weights[1]):.1f}) give {scores}. Top priority: {ranking[0][0]}.')
    swing = (first[0][1] - first[1][1]) + (second[0][1] - second[1][1])
    print(f'Signed A-minus-B margin moves from +0.64 to -0.64, a {float(swing):.2f}-point swing on the unit scale.')
    print('Identical data and strictly monotone scoring in both runs. Equal weights give a 0.50 tie.')


if __name__ == '__main__':
    main()
