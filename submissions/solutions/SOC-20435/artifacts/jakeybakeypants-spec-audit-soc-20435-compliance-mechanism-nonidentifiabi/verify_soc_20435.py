from fractions import Fraction as F
from math import comb


def observed_rate(informed_share, rate_uninformed, rate_informed):
    return (1 - informed_share) * rate_uninformed + informed_share * rate_informed


def binomial_likelihood(count, total, rate):
    return comb(total, count) * rate ** count * (1 - rate) ** (total - count)


def main():
    informed_share = F(1, 2)
    mechanisms = {
        'Information-sensitive': (F(4, 5), F(1, 5)),
        'Information-insensitive': (F(1, 2), F(1, 2)),
    }
    total = 100
    observed_rates = [observed_rate(informed_share, *rates) for rates in mechanisms.values()]
    total_variation = sum(
        abs(binomial_likelihood(count, total, observed_rates[0]) -
            binomial_likelihood(count, total, observed_rates[1]))
        for count in range(total + 1)
    ) / 2
    assert observed_rates == [F(1, 2), F(1, 2)]
    assert total_variation == 0
    for (name, (_, rate_informed)), marginal in zip(mechanisms.items(), observed_rates):
        print(f'{name}: observed noncompliance={float(marginal):.0%}, '
              f'noncompliance under universal verified information={float(rate_informed):.0%}')
    print(f'Total variation between the two exact outcome-count distributions (n={total}): {total_variation}')
    gap = abs(mechanisms['Information-sensitive'][1] - mechanisms['Information-insensitive'][1])
    assert gap == F(3, 10)
    print(f'Gap under universal verified information: {float(gap) * 100:.0f} percentage points')


if __name__ == '__main__':
    main()
