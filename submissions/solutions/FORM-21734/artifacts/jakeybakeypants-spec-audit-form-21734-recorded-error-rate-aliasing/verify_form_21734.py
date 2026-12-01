from fractions import Fraction as F
from math import comb


def count_law(n, error_risk, reporting_rate):
    q = error_risk * reporting_rate
    return [comb(n, k) * q**k * (1 - q)**(n - k) for k in range(n + 1)]


def main():
    n, k = 200, 2
    low_risk, low_reporting = F(1, 100), F(1)
    high_risk, high_reporting = F(1, 10), F(1, 10)
    threshold = F(1, 20)
    low = count_law(n, low_risk, low_reporting)
    high = count_law(n, high_risk, high_reporting)
    assert sum(low) == sum(high) == 1
    tv = sum(abs(a - b) for a, b in zip(low, high)) / 2
    assert tv == 0
    assert low_risk < threshold < high_risk
    print(f'Total variation across all {n + 1} recorded counts: {tv}')
    print(f'Recorded error probability in both models: {low_risk * low_reporting}')
    print(f'True error risks: {low_risk} and {high_risk}; threshold: {threshold}')
    print(f'High-risk model understates true risk by factor {high_risk / (high_risk * high_reporting)} if scored on recorded risk')
    print(f'Bayes factor for low versus high risk given {k} records: {low[k] / high[k]}')
    for prior in (F(1, 100), F(99, 100)):
        posterior = prior * low[k] / (prior * low[k] + (1 - prior) * high[k])
        assert posterior == prior
        decision = 'accept' if posterior >= F(19, 20) else 'reject'
        print(f'Prior={prior}; posterior probability true risk is below threshold={posterior}; decision={decision}')


if __name__ == '__main__':
    main()
