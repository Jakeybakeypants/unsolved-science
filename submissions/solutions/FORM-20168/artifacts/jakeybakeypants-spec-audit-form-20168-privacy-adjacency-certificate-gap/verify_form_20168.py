from fractions import Fraction
from itertools import combinations


def main():
    # Each word represents the binary records of two participants.
    probabilities = {
        '00': Fraction(1, 4),
        '01': Fraction(1, 2),
        '10': Fraction(1, 2),
        '11': Fraction(3, 4),
    }
    datasets = tuple(probabilities)
    events = ((), (0,), (1,), (0, 1))
    pairs = tuple(combinations(datasets, 2))
    one_participant = tuple(
        (left, right) for left, right in pairs
        if sum(a != b for a, b in zip(left, right)) == 1
    )

    def event_mass(dataset, event):
        p = probabilities[dataset]
        return sum((p if output else 1 - p for output in event), Fraction(0))

    def exact_bounds(neighbors):
        masses = [
            (event_mass(source, event), event_mass(target, event))
            for left, right in neighbors
            for source, target in ((left, right), (right, left))
            for event in events
        ]
        factor = max(a / b for a, b in masses if b)
        delta_at_two = max(a - 2 * b for a, b in masses)
        return factor, delta_at_two

    single = exact_bounds(one_participant)
    group = exact_bounds(pairs)
    assert single == (Fraction(2), Fraction(0))
    assert group == (Fraction(3), Fraction(1, 4))
    print(f'One participant may change: minimum factor = {single[0]}, minimum delta at factor 2 = {single[1]}')
    print(f'Up to two participants may change: minimum factor = {group[0]}, minimum delta at factor 2 = {group[1]}')
    print('Violating event under group adjacency: P(output=1 | 11) = 3/4 > 2 * P(output=1 | 00) = 1/2')


if __name__ == '__main__':
    main()
