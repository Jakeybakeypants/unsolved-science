from fractions import Fraction

# Each row gives population, detected fatal infections, detected nonfatal
# infections, undetected nonfatal infections, and uninfected people.
worlds = {
    'A': ((10000, 10, 90, 100, 9800), (10000, 20, 80, 700, 9200)),
    'B': ((10000, 10, 90, 700, 9200), (10000, 20, 80, 100, 9800)),
}


def observed(rows):
    return tuple((n, d, d + s) for n, d, s, _, _ in rows)


def brier(table, predictions):
    loss = sum(d * (1 - p)**2 + (c - d) * p**2
               for (_, d, c), p in zip(table, predictions))
    return loss / sum(c for _, _, c in table)


table = observed(worlds['A'])
assert table == observed(worlds['B'])
fixed_predictions = (Fraction(1, 10), Fraction(1, 5))
pooled = Fraction(3, 20)
print('Shared observed table (population, deaths, detected infections):', table)
print('Shared detected-case risk difference, group 2 minus group 1: +10.00 pp')
gaps = []
for name, rows in worlds.items():
    assert all(n == d + s + m + u and min(d, s, m, u) >= 0
               for n, d, s, m, u in rows)
    assert sum(d + s + m for _, d, s, m, _ in rows) == 1000
    risks = [Fraction(d, d + s + m) for _, d, s, m, _ in rows]
    gap = risks[1] - risks[0]
    gaps.append(gap)
    reference = brier(observed(rows), (pooled, pooled))
    score = brier(observed(rows), fixed_predictions)
    assert (reference, score) == (Fraction(51, 400), Fraction(1, 8))
    print(f'World {name}: infection risks {float(risks[0]):.2%} and {float(risks[1]):.2%}; true risk difference {float(100 * gap):+.2f} pp')
    print(f'  Detected-case Brier: pooled baseline {float(reference):.4f}, group predictor {float(score):.4f}')
assert gaps == [Fraction(-1, 40), Fraction(7, 80)]
print('Same observed inputs and baseline win, opposite signs for the infection-fatality disparity.')
