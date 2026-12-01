from fractions import Fraction
from math import comb


def nonlocal_probability(migration, exchange):
    return migration + (1 - migration) * exchange


def count_distribution(n, p):
    return [comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1)]


def main():
    n, observed = 100, 40
    low = Fraction(1, 10), Fraction(1, 3)
    high = Fraction(7, 20), Fraction(1, 13)
    p_low = nonlocal_probability(*low)
    p_high = nonlocal_probability(*high)
    assert p_low == p_high == Fraction(2, 5)
    a = count_distribution(n, p_low)
    b = count_distribution(n, p_high)
    assert sum(a) == sum(b) == 1
    tv = sum(abs(x - y) for x, y in zip(a, b)) / 2
    ratio = b[observed] / a[observed]
    threshold = Fraction(3, 10)
    assert tv == 0 and ratio == 1 and low[0] < threshold < high[0]
    print('Model: one object per independently sampled household; migrant households use nonlocal objects; local households do so via exchange.')
    print(f'Low migration: m={low[0]}, exchange={low[1]}, nonlocal probability={p_low}')
    print(f'High migration: m={high[0]}, exchange={high[1]}, nonlocal probability={p_high}')
    print(f'P(K={observed} out of {n}) in each history: {float(a[observed]):.8f}')
    print(f'Exact likelihood ratio: {ratio}; exact total variation over all {n + 1} counts: {tv}')
    print(f'Migration threshold {threshold}: low history fails, high history passes.')
    print('Even if the nonlocal probability is known exactly, compatible migration fractions span [0, 2/5].')
    print('Identical laws hold for every sample size because the Bernoulli probabilities are identical.')


if __name__ == '__main__':
    main()
