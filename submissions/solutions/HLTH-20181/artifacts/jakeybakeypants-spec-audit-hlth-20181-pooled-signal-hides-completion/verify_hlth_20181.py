from fractions import Fraction
from math import comb


def pooled_count_pmf(n, p):
    return tuple(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1))


def main():
    # Synthetic probabilities for mutually exclusive states: absent, partial, complete.
    high = tuple(Fraction(k, 10) for k in (2, 1, 7))
    low = tuple(Fraction(k, 10) for k in (2, 7, 1))
    n = 100
    assert sum(high) == sum(low) == 1
    p_high, p_low = sum(high[1:]), sum(low[1:])
    pmf_high = pooled_count_pmf(n, p_high)
    pmf_low = pooled_count_pmf(n, p_low)
    tv = sum(abs(a - b) for a, b in zip(pmf_high, pmf_low)) / 2
    cutoff = Fraction(1, 2)
    assert high[2] > cutoff > low[2]
    assert sum(pmf_high) == sum(pmf_low) == 1
    assert tv == 0
    print(f'Pooled positive probability: {p_high} versus {p_low}')
    print(f'Completion probability: {high[2]} versus {low[2]}')
    print(f'Identical likelihoods for all {n + 1} possible pooled counts: {pmf_high == pmf_low}')
    print(f'Total variation distance: {tv}; likelihood ratio at 80 positives: {pmf_high[80] / pmf_low[80]}')
    print(f'Completion greater than {cutoff}: {high[2] > cutoff} versus {low[2] > cutoff}')


if __name__ == '__main__':
    main()
