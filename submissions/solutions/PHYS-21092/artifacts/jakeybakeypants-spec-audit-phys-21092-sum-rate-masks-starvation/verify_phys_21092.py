from math import log2


def user_rates(power):
    gains = (15.0, 1.0)
    assert len(power) == len(gains)
    assert all(value >= 0.0 for value in power)
    assert sum(power) == 1.0
    return tuple(log2(1.0 + gain * value) for gain, value in zip(gains, power))


def main():
    baseline = user_rates((0.5, 0.5))
    candidate = user_rates((1.0, 0.0))
    sum_gain = sum(candidate) / sum(baseline) - 1.0
    assert sum_gain > 0.08
    assert min(baseline) > 0.5
    assert min(candidate) == 0.0
    print('Two users, fixed orthogonal effective channels, unit noise and total power')
    print('All rates in bit/s/Hz over the same resource')
    for name, rates in [('Equal-power baseline', baseline), ('Candidate', candidate)]:
        print(f'{name}: user rates={rates}, sum={sum(rates):.6f}, minimum={min(rates):.6f}')
    print(f'Sum-rate improvement: {sum_gain:.2%}')
    print(f'Users served at a 0.5 bit/s/Hz floor: {sum(rate >= 0.5 for rate in baseline)} -> {sum(rate >= 0.5 for rate in candidate)}')
    print('The candidate wins on sum rate and loses on minimum user rate.')


if __name__ == '__main__':
    main()
