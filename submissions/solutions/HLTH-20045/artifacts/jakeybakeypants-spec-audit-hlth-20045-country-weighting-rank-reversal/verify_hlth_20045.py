from fractions import Fraction


def main():
    populations = (900, 100)
    baseline = (630, 70)
    candidate = (810, 20)

    def rates(counts):
        assert all(0 <= c <= n for c, n in zip(counts, populations))
        return tuple(Fraction(c, n) for c, n in zip(counts, populations))

    def pooled(counts):
        return Fraction(sum(counts), sum(populations))

    def percent(x):
        return f'{float(x):.1%}'

    base_rates = rates(baseline)
    cand_rates = rates(candidate)
    base_mean = sum(base_rates) / len(populations)
    cand_mean = sum(cand_rates) / len(populations)
    pooled_delta = pooled(candidate) - pooled(baseline)
    mean_delta = cand_mean - base_mean
    gains = tuple(c - b for c, b in zip(cand_rates, base_rates))
    break_even = -gains[1] / (gains[0] - gains[1])

    assert pooled_delta == Fraction(13, 100)
    assert mean_delta == Fraction(-15, 100)
    assert gains[1] == Fraction(-1, 2)
    assert break_even == Fraction(5, 7)
    assert Fraction(1, 2) < break_even < Fraction(9, 10)

    print('Synthetic two-country coverage outcomes, identical for both scoring rules')
    print('Country coverage, baseline:', ', '.join(map(percent, base_rates)))
    print('Country coverage, candidate:', ', '.join(map(percent, cand_rates)))
    print(f'Population-weighted: {percent(pooled(baseline))} -> {percent(pooled(candidate))}; strict baseline win: {pooled_delta > 0}')
    print(f'Equal-country mean: {percent(base_mean)} -> {percent(cand_mean)}; strict baseline win: {mean_delta > 0}')
    print(f'The candidate wins exactly when the larger country receives weight greater than {break_even}.')


if __name__ == '__main__':
    main()
