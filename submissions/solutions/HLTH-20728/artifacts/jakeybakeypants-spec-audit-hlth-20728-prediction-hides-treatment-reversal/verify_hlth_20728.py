from collections import Counter
from fractions import Fraction
from random import Random


def population(world):
    rows = []
    for a in (0, 1):
        for j in range(4):
            y0, y1 = int(j == 0), int(j < 3)
            if world == 'negative':
                if a == 0:
                    y1 = 0
                else:
                    y0 = 1
            rows.append((a, y0, y1))
    return rows


def observed(rows):
    pairs = [(a, (y0, y1)[a]) for a, y0, y1 in rows] * 128
    Random(20728).shuffle(pairs)
    return pairs


def brier(pairs, predict):
    return sum((predict(a) - y) ** 2 for a, y in pairs) / len(pairs)


def risks(rows):
    return tuple(Fraction(sum(row[col] for row in rows), len(rows)) for col in (1, 2))


def main():
    positive, negative = population('positive'), population('negative')
    test_pos, test_neg = observed(positive), observed(negative)
    assert test_pos == test_neg
    print('Identical scored rows:', len(test_pos))
    print('Counts by (assigned treatment, favorable outcome):', sorted(Counter(test_pos).items()))
    for label, rows, test in [('positive', positive, test_pos), ('negative', negative, test_neg)]:
        baseline = brier(test, lambda a: Fraction(1, 2))
        candidate = brier(test, lambda a: Fraction(1 + 2 * a, 4))
        assert baseline == Fraction(1, 4) and candidate == Fraction(3, 16)
        r0, r1 = risks(rows)
        print(f'{label}: baseline Brier={baseline}; candidate Brier={candidate}; relative improvement={(baseline - candidate) / baseline:.0%}')
        print(f'  Pr(Y(0)=1)={r0}; Pr(Y(1)=1)={r1}; average treatment effect={r1 - r0}')
    r0, r1 = risks(positive)
    assert r1 - r0 == Fraction(1, 2)
    r0, r1 = risks(negative)
    assert r1 - r0 == -Fraction(1, 4)
    print('Same observable data and score improvement; opposite causal conclusions.')


if __name__ == '__main__':
    main()
