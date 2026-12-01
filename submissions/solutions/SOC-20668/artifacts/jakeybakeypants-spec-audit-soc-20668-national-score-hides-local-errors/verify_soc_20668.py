from fractions import Fraction

# Each pair gives regional output losses in percentage points.
# Pre-shock output shares are 3/4 for region A and 1/4 for region B.
scenarios = [(10, 2), (14, 4), (20, 6)]
truth = [(m - d, m + 3*d) for m, d in scenarios]
baseline = [(m + 1 - d//2, m + 1 + 3*(d//2)) for m, d in scenarios]
candidate = [(m + d, m - 3*d) for m, d in scenarios]


def national(pair):
    a, b = pair
    return Fraction(3*a + b, 4)


def national_mse(predictions):
    return sum((national(p) - national(y))**2 for p, y in zip(predictions, truth)) / len(truth)


def regional_mse(predictions):
    return sum(Fraction(3*(a - x)**2 + (b - y)**2, 4)
               for (a, b), (x, y) in zip(predictions, truth)) / len(truth)


def correct_rankings(predictions):
    return sum((b - a)*(y - x) > 0 for (a, b), (x, y) in zip(predictions, truth))


assert [national(p) for p in candidate] == [national(y) for y in truth]
assert (national_mse(baseline), national_mse(candidate)) == (1, 0)
assert (regional_mse(baseline), regional_mse(candidate)) == (15, 224)
assert (correct_rankings(baseline), correct_rankings(candidate)) == (3, 0)
print('National loss MSE: baseline = 1, candidate = 0 (candidate wins)')
print('Output-weighted regional loss MSE: baseline = 15, candidate = 224 (baseline wins)')
print(f'Regional MSE multiplier: {float(regional_mse(candidate)/regional_mse(baseline)):.2f}x')
print('Correct rankings of regional losses: baseline = 3/3, candidate = 0/3')