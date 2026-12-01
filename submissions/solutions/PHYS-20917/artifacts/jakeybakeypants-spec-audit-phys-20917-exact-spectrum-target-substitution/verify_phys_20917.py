from collections import Counter
from fractions import Fraction
from itertools import combinations, product

SIGNS = (-1, 1)
WINDOW = 5


def independent_windows():
    return Counter(product(SIGNS, repeat=WINDOW))


def parity_windows():
    counts = Counter()
    for signs in product(SIGNS, repeat=6):
        blocks = tuple(value for a, b in zip(signs[::2], signs[1::2]) for value in (a, b, a * b))
        for phase in range(3):
            counts[blocks[phase:phase + WINDOW]] += 1
    return counts


def marginal(counts, positions):
    projected = Counter()
    for window, weight in counts.items():
        projected[tuple(window[i] for i in positions)] += weight
    total = sum(counts.values())
    return {values: Fraction(weight, total) for values, weight in projected.items()}


def third_moment(counts):
    numerator = sum(a * b * c * weight for (a, b, c), weight in marginal(counts, (0, 1, 2)).items())
    return numerator


if __name__ == '__main__':
    independent = independent_windows()
    parity = parity_windows()
    single = {(value,): Fraction(1, 2) for value in SIGNS}
    pair = {values: Fraction(1, 4) for values in product(SIGNS, repeat=2)}

    for counts in (independent, parity):
        for i in range(WINDOW):
            assert marginal(counts, (i,)) == single
        for positions in combinations(range(WINDOW), 2):
            assert marginal(counts, positions) == pair

    moments = tuple(third_moment(counts) for counts in (independent, parity))
    all_positive = tuple(marginal(counts, (0, 1, 2))[(1, 1, 1)] for counts in (independent, parity))
    assert moments == (Fraction(0), Fraction(1, 3))
    assert all_positive == (Fraction(1, 8), Fraction(1, 6))
    print('Both models match exactly on all 5 single-time and 10 two-time distributions in the window.')
    print('Consecutive third moments, independent versus parity:', *(str(value) for value in moments))
    print('Probability of three consecutive positive values:', *(str(value) for value in all_positive))
