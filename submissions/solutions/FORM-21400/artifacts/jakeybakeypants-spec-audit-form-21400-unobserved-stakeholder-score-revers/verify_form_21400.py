from fractions import Fraction


def outcomes(successes, size=100):
    return (1,) * successes + (0,) * (size - successes)


def mean(values):
    return Fraction(sum(values), len(values))


def points(delta):
    return f'{float(100 * delta):+.1f} percentage points'


def main():
    public_baseline = outcomes(60)
    public_candidate = outcomes(90)
    omitted_baseline = outcomes(60)
    worlds = {'harmful': outcomes(10), 'beneficial': outcomes(90)}
    baseline_all = public_baseline + omitted_baseline
    traces = {}
    gains = {}

    for world, omitted_candidate in worlds.items():
        # The fixed public benchmark sees only the online cohort.
        traces[world] = tuple(zip(public_baseline, public_candidate))
        public_gain = mean(public_candidate) - mean(public_baseline)
        gains[world] = mean(public_candidate + omitted_candidate) - mean(baseline_all)
        assert public_gain > 0
        print(f'{world}: public baseline {mean(public_baseline):.0%}, candidate {mean(public_candidate):.0%}; gain {points(public_gain)}; beats baseline')
        print(f'{world}: all affected users baseline {mean(baseline_all):.0%}, candidate {mean(public_candidate + omitted_candidate):.0%}; gain {points(gains[world])}')

    assert traces['harmful'] == traces['beneficial']
    assert gains == {'harmful': Fraction(-1, 10), 'beneficial': Fraction(3, 10)}
    low = mean(public_candidate + outcomes(0)) - mean(baseline_all)
    high = mean(public_candidate + outcomes(100)) - mean(baseline_all)
    assert (low, high) == (Fraction(-3, 20), Fraction(7, 20))
    print('All 100 paired public outcomes are identical in the two worlds.')
    print(f'Sharp gain bounds even if omitted cohort size and baseline are known: {points(low)} to {points(high)}.')


if __name__ == '__main__':
    main()
