from fractions import Fraction
from itertools import combinations
from math import isqrt


def kendall_tau(observed, predicted):
    signs = []
    for i, j in combinations(range(len(observed)), 2):
        product = (observed[i] - observed[j]) * (predicted[i] - predicted[j])
        assert product != 0, 'This fixture requires untied values'
        signs.append(1 if product > 0 else -1)
    return Fraction(sum(signs), len(signs)), signs.count(1)


def mean_squared_error(observed, predicted):
    return Fraction(sum((y - p) ** 2 for y, p in zip(observed, predicted)), len(observed))


observed = (1, 2, 3, 4, 5)
baseline_tau, baseline_pairs = kendall_tau(observed, observed)
baseline_mse = mean_squared_error(observed, observed)
assert (baseline_tau, baseline_pairs, baseline_mse) == (1, 10, 0)
print(f'Baseline: Kendall tau={baseline_tau}, concordant pairs={baseline_pairs}/10, MSE={baseline_mse}, RMSE=0')

for offset in (100, 1000, 10000):
    predicted = tuple(value + offset for value in observed)
    tau, pairs = kendall_tau(observed, predicted)
    mse = mean_squared_error(observed, predicted)
    assert (tau, pairs) == (baseline_tau, baseline_pairs)
    assert mse == offset ** 2
    rmse = isqrt(mse.numerator)
    assert rmse ** 2 == mse
    print(f'Offset={offset}: Kendall tau={tau}, concordant pairs={pairs}/10, MSE={mse}, RMSE={rmse}')

print('Every pairwise difference is invariant under a common offset, while RMSE equals the absolute offset.')
