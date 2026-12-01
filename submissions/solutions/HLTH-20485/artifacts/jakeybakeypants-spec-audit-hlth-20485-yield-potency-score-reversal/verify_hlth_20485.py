from fractions import Fraction


def main():
    # Synthetic matched cases with equal inputs and a common readout time.
    # Each pair records total recovered cells and cells meeting one functional endpoint.
    baseline = [(100 * k, 60 * k) for k in range(1, 9)]
    candidate = [(200 * k, 40 * k) for k in range(1, 9)]
    for (bt, bf), (ct, cf) in zip(baseline, candidate):
        assert 0 <= bf <= bt and 0 <= cf <= ct
        assert ct > bt and cf < bf

    bt, bf = map(sum, zip(*baseline))
    ct, cf = map(sum, zip(*candidate))
    yield_ratio = Fraction(ct, bt)
    functional_ratio = Fraction(cf, bf)
    tie_weight = (1 - functional_ratio) / (yield_ratio - functional_ratio)

    def score(yield_weight):
        return yield_weight * yield_ratio + (1 - yield_weight) * functional_ratio

    assert tie_weight == Fraction(1, 4)
    assert score(tie_weight) == 1
    assert score(Fraction(1)) > 1 > score(Fraction(0))
    assert score(Fraction(1, 2)) > 1 > score(Fraction(1, 5))

    print(f'Baseline: total={bt}, functional={bf}, functional fraction={bf / bt:.0%}')
    print(f'Candidate: total={ct}, functional={cf}, functional fraction={cf / ct:.0%}')
    print(f'Yield ratio={yield_ratio}; functional output ratio={functional_ratio}')
    print('All eight matched cases gain total cells and lose functional cells.')
    for weight in (Fraction(0), Fraction(1, 5), tie_weight, Fraction(1, 2), Fraction(1)):
        value = score(weight)
        verdict = 'PASS' if value > 1 else 'FAIL'
        print(f'Yield weight={weight}: score={value}, baseline=1, strict improvement={verdict}')


if __name__ == '__main__':
    main()
